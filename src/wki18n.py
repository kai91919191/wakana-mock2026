"""Find and replace the translatable text of the Wakana mock page.

walk(doc, tr) calls tr(text, kind) for every piece of visible English text (HTML text, a few attributes,
and text inside the single-quoted strings of the scripts) and puts back whatever tr returns.
With a tr that only records, it lists the texts; with a tr that looks up a dictionary, it translates the page.
"""
import re

ATTR = re.compile(r'\b(alt|aria-label|placeholder|title)="([^"]*)"')
ENT = re.compile(r'&[a-zA-Z]+;|&#\d+;')
JSLIT = re.compile(r"""/\*.*?\*/|//[^\n]*|(?<=\()/(?:\\.|\[[^\]\n]*\]|[^/\n\\\[])+/[gimsuy]*|'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)\"""", re.S)
# sentences that inline tags split into pieces: each is translated as one unit, with its tags written <1>..</1>
JOIN_RE = [re.compile(x) for x in (
    r'(?<=>)(Make memories<br>at <em[^>]*>Wakana</em>\.)(?=</h1>)',
    r'(?<=>)(<em[^>]*>\+1,000,000</em> shots taken[^<]*)(?=</p>)',
    r'(?<=>)(<strong[^>]*>About 1 hour</strong> from check-in[^<]*)(?=</p>)',
    r'(?<=>)(Tap <b>i</b> to learn more[^<]*)(?=</p>)',
    r'(?<=>)(Insurance is only <b>&yen;500 per person</b>\.)(?=</p>)',
    r'(?<=>)(Best for <b>first-timers</b>)(?=</span>)',
    r'(?<=>)(Studio photos: <strong[^>]*>[^<]*</strong>[^<]*)(?=</p>)',
    r'(?<=>)(Yes\. Please book them on our website when you <a href="#plans">choose a plan</a>\.)(?=</p>)',
    r'(?<=>)(To change your booking,[^<]*<a href="#contact">contact form</a>\.)(?=</p>)',
    r'(?<=>)(Yes\. Please contact us using the <a href="#contact"[^>]*>contact form</a>\.)(?=</p>)',
    r'(?<=<p class="ct-grp-lead">)(.+?)(?=</p>)',
    r'(?<=<p class="ct-total" aria-live="polite">)(.+?)(?=</p>)',
)]
TAG = re.compile(r'<(/?)([a-z0-9]+)([^>]*)>')


def _joined(inner, tr):
    opens, stack = [], []

    def to_ph(m):
        if m.group(2) == 'br':
            return '<br>'
        if m.group(1):
            return '</%d>' % stack.pop()
        opens.append(m.group(0)); stack.append(len(opens))
        return '<%d>' % len(opens)

    names = [m.group(2) for m in TAG.finditer(inner) if not m.group(1) and m.group(2) != 'br']
    out = tr(TAG.sub(to_ph, inner), 'joined')
    out = re.sub(r'</(\d)>', lambda m: '</%s>' % names[int(m.group(1)) - 1], out)
    return re.sub(r'<(\d)>', lambda m: opens[int(m.group(1)) - 1], out)


def has_words(t):
    return len(re.findall(r'[A-Za-z]', ENT.sub('', t))) >= 2


def _text(t, tr, kind):
    core = t.strip()
    if not core or not has_words(core):
        return t
    lead = t[:len(t) - len(t.lstrip())]
    trail = t[len(t.rstrip()):]
    return lead + tr(core, kind) + trail


def _attrs(tag, tr):
    return ATTR.sub(lambda m: '%s="%s"' % (m.group(1), _text(m.group(2), tr, 'attr')), tag)


def _fragment(v, tr, kind):
    """v is markup or text, possibly starting or ending in the middle of a tag."""
    lt, gt = v.find('<'), v.find('>')
    head = ''
    if gt >= 0 and (lt < 0 or gt < lt):
        head, v = v[:gt + 1], v[gt + 1:]
    tail = ''
    lt, gt = v.rfind('<'), v.rfind('>')
    if lt >= 0 and lt > gt:
        v, tail = v[:lt], v[lt:]
    out = [_attrs(head, tr)]
    for i, tok in enumerate(re.split(r'(<[^>]*>)', v)):
        out.append(_attrs(tok, tr) if i % 2 else _text(tok, tr, kind))
    out.append(_attrs(tail, tr))
    return ''.join(out)


def _js_decode(v):
    v = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), v)
    return v.replace("\\'", "'").replace('\\\\', '\\')


def _js_encode(v, q="'"):
    return v.replace('\\', '\\\\').replace(q, '\\' + q)


SKIPLIT = re.compile(r'^(?:[a-z0-9_.#-]+|[.#\[][^ ]*|.*\[data-.*|.*\bpx\b.*|input\[.*|[a-z-]+:[^ ].*|https?:.*|images/.*)$')


def _js_literal(m, tr):
    q = "'" if m.group(1) is not None else '"'
    raw = m.group(1) if m.group(1) is not None else m.group(2)
    if raw is None:                      # a comment or a regular expression: leave alone
        return m.group(0)
    if '\\n' in raw or '\\d' in raw or '\\s' in raw:
        return m.group(0)
    v = _js_decode(raw).replace('\\"', '"')
    if not has_words(v):
        return m.group(0)
    if '<' in v or '>' in v or '="' in v:
        if '<' not in v and '>' not in v:        # a bare attribute piece such as ' role="tab" id="x-'
            new = _attrs(v, tr)
        else:
            new = _fragment(v, tr, 'js')
    else:
        if SKIPLIT.match(v.strip()):
            return m.group(0)
        new = _text(v, tr, 'jstext')
    return q + _js_encode(new, q) + q if new != v else m.group(0)


def walk(doc, tr):
    held = []

    def hold(text):
        held.append(text)
        return '\x00%d\x00' % (len(held) - 1)

    for rx in JOIN_RE:
        doc = rx.sub(lambda m: hold(_joined(m.group(1), tr)), doc)
    parts = re.split(r'(<script>.*?</script>|<style>.*?</style>)', doc, flags=re.S)
    for i, p in enumerate(parts):
        if p.startswith('<style>'):
            continue
        if p.startswith('<script>window.WK_AVAIL'):
            continue
        if p.startswith('<script>'):
            parts[i] = JSLIT.sub(lambda m: _js_literal(m, tr), p)
        else:
            parts[i] = _fragment(p, tr, 'html') if False else _html(p, tr)
    doc = ''.join(parts)
    return re.sub('\x00(\\d+)\x00', lambda m: held[int(m.group(1))], doc)


def _html(p, tr):
    out = []
    for i, tok in enumerate(re.split(r'(<[^>]*>)', p)):
        out.append(_attrs(tok, tr) if i % 2 else _text(tok, tr, 'html'))
    return ''.join(out)


NORM = (('&yen;', '\u00a5'), ('&ldquo;', '\u201c'), ('&rdquo;', '\u201d'), ('&rsquo;', '\u2019'))
# texts that follow a pattern are translated through one template
PATTERNS = ((re.compile(r'^under (\d+) cm$'), 'under {0} cm'),)


def norm(t):
    for a, b in NORM:
        t = t.replace(a, b)
    return t


def lookup(table, t):
    """the translation of one text, or None"""
    k = norm(t)
    if k in table:
        return table[k]
    for rx, key in PATTERNS:
        m = rx.match(k)
        if m and key in table:
            return table[key].replace('{0}', m.group(1))
    return None


def walk_free(doc, tr):
    """like walk, for an already translated page: no joined sentences"""
    parts = re.split(r'(<script>.*?</script>|<style>.*?</style>)', doc, flags=re.S)
    for i, p in enumerate(parts):
        if p.startswith('<style>') or p.startswith('<script>window.WK_AVAIL'):
            continue
        parts[i] = JSLIT.sub(lambda m: _js_literal(m, tr), p) if p.startswith('<script>') else _html(p, tr)
    return ''.join(parts)
