"""Build the 12 language pages of Wakana Photography. Run through src/build.py, which builds both sites.

  src/photography/page.html                  the page, in English
  src/photography/translations/<lang>.json   {"English text": "translation"}, one file per language
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import wki18n

TITLE_EN = 'Wakana Photography | Professional photographer in Tokyo and all over Japan'
DESC_EN = 'A professional photographer for your trip to Japan. Based in Tokyo, ready to travel anywhere in Japan. Couples, families, friends and solo travelers, with kimono rental included if you like. Guide prices from ¥18,000.'

# what the page's script says: the request that the visitor copies, and short messages
WORDS = {
    'hello': 'Hello Wakana Photography,', 'want': 'I would like a quote for a photo shoot in Japan.',
    'name': 'Name:', 'email': 'Email:', 'dates': 'Dates in Japan:', 'people': 'People:', 'kind': 'Kind of shoot:', 'kimono': 'Kimono:', 'notes': 'Notes:',
    'open': 'not decided yet', 'thanks': 'Thank you!',
    'needName': 'Please add your name, then press the button again.', 'needEmail': 'Please check your email address, then press the button again.',
    'copied': 'Copied. Paste it into an email to us.', 'selected': 'Selected. Press Ctrl or Cmd + C to copy.',
}

# On the English page the small labels above the headings are Japanese. On the Japanese page they are English.
JA_LABELS = {'撮影例': 'Example shoots', '着物レンタル': 'Kimono rental', 'ご利用の流れ': 'How it works', 'カメラマン　増渕 陽': 'Photographer',
             '作品': 'Recent photos', 'よくある質問': 'FAQ', 'お問い合わせ': 'Get a quote'}

G = 'https://fonts.googleapis.com/css2?'
LATIN = 'family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500'
ZEN = 'family=Zen+Kaku+Gothic+New:wght@400;500;700'
MINCHO = 'family=Shippori+Mincho:wght@500;600'
F_DISPLAY = '"Cormorant Garamond","Shippori Mincho","Hiragino Mincho ProN",Georgia,serif'
F_BODY = '"Zen Kaku Gothic New","Hiragino Sans","Yu Gothic",system-ui,sans-serif'
FONTS = {   # code: (Google Fonts families, headings, text)
    '*': ([LATIN, MINCHO, ZEN], F_DISPLAY, F_BODY),
    'zh-hans': ([LATIN, MINCHO, 'family=Noto+Serif+SC:wght@500;600'], '"Cormorant Garamond","Noto Serif SC","Songti SC",SimSun,serif', '"PingFang SC","Microsoft YaHei","Noto Sans SC","Noto Sans CJK SC",system-ui,sans-serif'),
    'zh-hant': ([LATIN, MINCHO, 'family=Noto+Serif+TC:wght@500;600'], '"Cormorant Garamond","Noto Serif TC","Songti TC",PMingLiU,serif', '"PingFang TC","Microsoft JhengHei","Noto Sans TC","Noto Sans CJK TC",system-ui,sans-serif'),
    'ko': ([LATIN, MINCHO, 'family=Noto+Serif+KR:wght@500;600'], '"Cormorant Garamond","Noto Serif KR",AppleMyungjo,Batang,serif', '"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR","Noto Sans CJK KR",system-ui,sans-serif'),
    'th': ([LATIN, MINCHO, 'family=Noto+Serif+Thai:wght@500;600', 'family=Noto+Sans+Thai:wght@400;500'], '"Cormorant Garamond","Noto Serif Thai",Thonburi,serif', '"Noto Sans Thai",Thonburi,"Leelawadee UI",Tahoma,system-ui,sans-serif'),
    'vi': ([LATIN, MINCHO, 'family=Be+Vietnam+Pro:wght@400;500'], '"Cormorant Garamond",Georgia,serif', '"Be Vietnam Pro",system-ui,sans-serif'),
}
# type rules for scripts without capitals or italics, and for longer words
_UPRIGHT = '.hero h1 em,.ph span,.hero-photo figcaption,.kimono-photos figcaption,.portrait figcaption{font-style:normal}'
_CJK = _UPRIGHT + ('h1,h2,h3{letter-spacing:0;line-height:1.4}.hero h1{font-size:clamp(34px,4.3vw,58px);line-height:1.32}.head h2{font-size:clamp(28px,3.3vw,42px);line-height:1.38}'
                   '.card h3{font-size:22px;line-height:1.45}.points h3,.steps h3,.ready h3{font-size:21px}.also h2{font-size:clamp(24px,2.6vw,31px)}.qa summary{font-size:19px;line-height:1.5}'
                   '.facts b{font-size:19px;line-height:1.4}.ph span,.hero-photo figcaption,.kimono-photos figcaption,.portrait figcaption{font-size:14.5px}'
                   '.btn,.link-caps,.card .ask{letter-spacing:.05em;font-size:14px}.top .btn{font-size:13px;letter-spacing:.04em}.tags,.eyebrow,.brand small,footer small,.reach b,.card .price span,.f label,.f legend{letter-spacing:.06em}'
                   '.tags,.f label,.f legend{font-size:13px}.eyebrow{font-size:13.5px}.card .price span,.reach b{font-size:12.5px}')
CSS = {
    'ja': _CJK + '@media (min-width:901px){.hero h1{font-size:clamp(34px,3.7vw,50px)}}body{line-break:strict}h1,h2,h3,p,li,summary,dd,figcaption{word-break:auto-phrase}.head .jp{font-family:var(--body);font-size:12px;letter-spacing:.2em;text-transform:uppercase}',
    'zh-hans': _CJK, 'zh-hant': _CJK,
    'ko': _CJK + 'body{word-break:keep-all}',
    'th': _CJK + 'h1,h2,h3{line-height:1.5}.hero h1{line-height:1.42}.head h2{line-height:1.45}.btn,.link-caps,.card .ask,.tags,.eyebrow,.brand small,footer small,.reach b,.card .price span,.f label,.f legend,.top nav,.top .btn,.ph b{letter-spacing:0}.btn{line-height:1.3}',
    'vi': '.hero h1{line-height:1.16;font-size:clamp(38px,4.3vw,56px)}h2,h3{line-height:1.22}',
    'de': 'h1,h2,h3{overflow-wrap:break-word}.hero h1{font-size:clamp(38px,5vw,66px)}p,li,dd{hyphens:auto;-webkit-hyphens:auto;hyphenate-limit-chars:12 5 5}',
}
NAVBP = {'*': 1020, 'de': 1100, 'es': 1100, 'fr': 1100, 'it': 1100, 'vi': 1100, 'id': 1100, 'th': 1060}

JOIN = (re.compile(r'(?<=<h1>)(.+?)(?=</h1>)'), re.compile(r'(?<=<small>)(Based in Tokyo<br>[^<]*)(?=</small>)'))
NOTE = re.compile(r'\{\{[^{}]*\}\}')
SOON = 'Photo to come: '


def build(code, site, tab_site, tab, missing):
    """site: the module src/build.py, for the language list, the language dialog and the page address"""
    L = site.BY[code]
    doc = open(os.path.join(HERE, 'page.html'), encoding='utf-8').read()

    def T(t):
        if code == 'en':
            return NOTE.sub('', t)
        v = tab.get(t)
        if v is None:
            missing.setdefault(code, []).append(t) if t not in missing.get(code, []) else None
            return NOTE.sub('', t)
        return v

    def tr(t, kind):
        t = wki18n.norm(t)
        if t.startswith('@@'):
            return t
        if t.startswith(SOON):
            t = T(SOON + '{0}').replace('{0}', T(t[len(SOON):]))
        else:
            t = T(t)
        return t.replace('"', '&quot;') if kind == 'attr' else t

    held = []

    def hold(t):
        held.append(t)
        return '\x00%d\x00' % (len(held) - 1)

    for rx in JOIN:
        assert len(rx.findall(doc)) == 1, rx.pattern
        doc = rx.sub(lambda m: hold(wki18n._joined(m.group(1), tr)), doc)
    parts = re.split(r'(<script>.*?</script>|<style>.*?</style>|<!--.*?-->|<head>|<meta name="claude:search"[^>]*>|<span class="jp"[^>]*>[^<]*</span>)', doc, flags=re.S)
    for i, p in enumerate(parts):
        if i % 2 == 0:
            parts[i] = wki18n._html(p, tr)
        elif p.startswith('<span class="jp"') and code == 'ja':
            t = re.sub(r'<[^>]*>', '', p)
            parts[i] = '<span class="jp" lang="en">%s</span>' % JA_LABELS[t]
    doc = re.sub('\x00(\\d+)\x00', lambda m: held[int(m.group(1))], ''.join(parts))

    def rep(a, b, n=1):
        nonlocal doc
        assert doc.count(a) == n, (a, doc.count(a), n)
        doc = doc.replace(a, b)

    fam, disp, body = FONTS.get(code, FONTS['*'])
    rep('<!-- FONTS -->', '<link href="%s%s&display=swap" rel="stylesheet">' % (G, '&'.join(fam)))
    rep('@@DISPLAY@@', disp)
    rep('@@BODY@@', body)
    rep('@@TAG@@', L['tag'])
    rep('@@NAVBP@@', str(NAVBP.get(code, NAVBP['*'])))
    ST = (lambda t: t) if code == 'en' else (lambda t: tab_site[t])
    rep('@@LANGLABEL@@', '%s: %s' % (ST('Language'), L['native']))
    rep('@@SHORT@@', L['short'])
    rep('@@GLOBE@@', site.GLOBE)
    rep('@@WORDS@@', json.dumps({k: T(v) for k, v in WORDS.items()}, ensure_ascii=False).replace('</', '<\\/'))
    if code != 'en':   # one folder down; links to the kimono site stay in the same language (before the dialog goes in: its English link is also "../")
        doc = doc.replace('href="../"', 'href="../../%s/"' % code).replace('="../images/', '="../../images/')
        doc = re.sub(r'(src|data-full)="img/', r'\1="../img/', doc)
    css = site.LANG_CSS + CSS.get(code, '') + '\n'
    rep('<!-- LANGUAGE DIALOG -->', '<style>' + css + '</style>\n' + site.dialog(code, ST).rstrip('\n'))

    base = site.BASE + 'photography/'
    me = base + ('' if code == 'en' else code + '/')
    title, desc = site.esc(T(TITLE_EN)), site.esc(T(DESC_EN))
    head = ['<!-- Built from src/photography/ by src/build.py. Do not edit this page: change src/ and run the build (see README.md). -->',
            '<meta name="robots" content="noindex, nofollow">', '<title>%s</title>' % title, '<meta name="description" content="%s">' % desc, '<link rel="canonical" href="%s">' % me]
    for l in sorted(site.LANGS, key=lambda x: x['code'] != 'en'):
        head.append('<link rel="alternate" hreflang="%s" href="%s">' % (l['tag'], base + ('' if l['code'] == 'en' else l['code'] + '/')))
    head += ['<link rel="alternate" hreflang="x-default" href="%s">' % base, '<meta property="og:type" content="website">', '<meta property="og:site_name" content="Wakana Photography">',
             '<meta property="og:title" content="%s">' % title, '<meta property="og:description" content="%s">' % desc, '<meta property="og:url" content="%s">' % me, '<meta property="og:locale" content="%s">' % L['og']]
    rep('<!-- HEAD: title, description and language links are written by the build -->', '\n'.join(head))
    if code == 'en':   # only the English page looks at the browser language
        have = json.dumps([l['code'] for l in site.LANGS if l['code'] != 'en'])
        rep('<body>\n', '<body>\n' + site.DETECT_JS % dict(have=have, index=''))
    assert '@@' not in doc and '\x00' not in doc and '{{' not in doc, code
    return keep_words(doc, code)


# words that must not be split at the end of a line (U+2060 = no line break here)
KEEP = {'*': ['Senso-|ji'],
        'th': ['มือ|อาชีพ', 'อา|ซา|กุ|สะ', 'เซ็น|โซ|จิ', 'นา|กา|มิ|เสะ', 'สุ|มิ|ดะ', 'คา|มิ|นา|ริ|มง', 'อา|ซึ|มะ|บา|ชิ', 'มา|สุ|บุ|จิ', 'บริ|ษัท', 'นาย|แบบ', 'นาง|แบบ']}


def keep_words(doc, code):
    """only in the visible text; not in attributes, scripts, the title or the form options (these get copied)"""
    parts = re.split(r'(<(script|style|title|option)\b.*?</\2>|<[^>]+>)', doc, flags=re.S)
    out = []
    for i in range(0, len(parts), 3):
        t = parts[i]
        for w in KEEP['*'] + KEEP.get(code, []):
            t = t.replace(w.replace('|', ''), w.replace('|', '\u2060'))
        out.append(t)
        if i + 1 < len(parts):
            out.append(parts[i + 1])
    return ''.join(out)


def keys(site):
    """every English text of the page, in the order of the page"""
    m = {}
    build('ja', site, {'Language': '', 'Close': '', 'Asia': '', 'Europe': ''}, {}, m)
    return m['ja']


def load():
    d = os.path.join(HERE, 'translations')
    return {f[:-5]: json.load(open(os.path.join(d, f), encoding='utf-8')) for f in sorted(os.listdir(d)) if f.endswith('.json')}
