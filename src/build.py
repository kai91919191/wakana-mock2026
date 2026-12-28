"""Build the 12 language pages of the site from one English page and the translations.

  python3 src/build.py           write index.html (English) and <lang>/index.html
  python3 src/build.py --check   write nothing; say whether the pages in the repository match src/

  src/page.html                  the page, in English. Change text, layout, prices and scripts here.
  src/translations/<lang>.json   {"English text": "translation"}, one file per language
  src/ja_home.py                 the price list that only the Japanese home page has
  src/photography/               the photography site (photography/ and photography/<lang>/), built by the same run

A text without a translation stays in English and is listed at the end of the run.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wki18n, ja_home

SRC = os.path.join(HERE, 'page.html')
ROOT = os.path.dirname(HERE)
BASE = 'https://kai91919191.github.io/wakana-mock2026/'   # change this when the site moves to its real address

# code = folder name. tag = html lang / hreflang. locale = Intl locale for dates and lists.
LANGS = [
    dict(code='ja', tag='ja', locale='ja-JP', og='ja_JP', comma='、', native='日本語', short='JA', group=0),
    dict(code='en', tag='en', locale='en-GB', og='en_US', comma=', ', native='English', short='EN', group=0),
    dict(code='zh-hans', tag='zh-Hans', locale='zh-CN', og='zh_CN', comma='、', native='简体中文', short='简体', group=0),
    dict(code='zh-hant', tag='zh-Hant', locale='zh-TW', og='zh_TW', comma='、', native='繁體中文', short='繁體', group=0),
    dict(code='ko', tag='ko', locale='ko-KR', og='ko_KR', comma=', ', native='한국어', short='KO', group=0),
    dict(code='th', tag='th', locale='th-TH-u-ca-gregory', og='th_TH', comma=' ', native='ภาษาไทย', short='TH', group=1),
    dict(code='id', tag='id', locale='id-ID', og='id_ID', comma=', ', native='Bahasa Indonesia', short='ID', group=1),
    dict(code='vi', tag='vi', locale='vi-VN', og='vi_VN', comma=', ', native='Tiếng Việt', short='VI', group=1),
    dict(code='fr', tag='fr', locale='fr-FR', og='fr_FR', comma=', ', native='Français', short='FR', group=2),
    dict(code='de', tag='de', locale='de-DE', og='de_DE', comma=', ', native='Deutsch', short='DE', group=2),
    dict(code='it', tag='it', locale='it-IT', og='it_IT', comma=', ', native='Italiano', short='IT', group=2),
    dict(code='es', tag='es', locale='es-ES', og='es_ES', comma=', ', native='Español', short='ES', group=2),
]
BY = {l['code']: l for l in LANGS}

EN_FONT = "Jost, 'Yu Gothic', system-ui, sans-serif"
FONT = {   # Latin letters and digits stay in Jost; each script then falls to the fonts the visitor's device already has
    'ja': "Jost, 'Hiragino Sans', 'Hiragino Kaku Gothic ProN', 'Yu Gothic', 'Noto Sans JP', 'Noto Sans CJK JP', Meiryo, system-ui, sans-serif",
    'zh-hans': "Jost, 'PingFang SC', 'Microsoft YaHei', 'Noto Sans SC', 'Noto Sans CJK SC', system-ui, sans-serif",
    'zh-hant': "Jost, 'PingFang TC', 'Microsoft JhengHei', 'Noto Sans TC', 'Noto Sans CJK TC', system-ui, sans-serif",
    'ko': "Jost, 'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans KR', 'Noto Sans CJK KR', system-ui, sans-serif",
    'th': "Jost, 'Noto Sans Thai', Thonburi, 'Leelawadee UI', Tahoma, system-ui, sans-serif",
}
JOST_LINK = 'https://fonts.googleapis.com/css2?family=Jost:wght@400;500;600&display=swap'
VI_LINK = 'https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600&display=swap'
TH_LINK = 'https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;500;600&display=swap'

# small per-language type rules (line breaking and room for tall scripts)
CSS = {
    '*': "body { overflow-wrap: break-word; } .pb-price, .pb-only, .pb-lines li.empty span { white-space: normal; }",
    'ja': ".brand .wm { letter-spacing: 0.12em; } h1 ruby { ruby-position: over; } h1 rt { font-size: 0.3em; font-weight: 500; line-height: 1.2; letter-spacing: 0.3em; } body { line-break: strict; } h1, h2, h3, h4, summary, legend, p, li, dt, dd, figcaption { word-break: auto-phrase; } p, li, dd { text-wrap: pretty; }"
          " h1 { line-height: 1.22 !important; letter-spacing: 0 !important; } h2 { line-height: 1.3 !important; letter-spacing: 0 !important; }",
    'zh-hans': "h1 { line-height: 1.22 !important; letter-spacing: 0 !important; } h2 { line-height: 1.3 !important; letter-spacing: 0 !important; }",
    'zh-hant': "h1 { line-height: 1.22 !important; letter-spacing: 0 !important; } h2 { line-height: 1.3 !important; letter-spacing: 0 !important; }",
    'ko': "body { word-break: keep-all; } h1 { line-height: 1.22 !important; letter-spacing: 0 !important; } h2 { line-height: 1.3 !important; letter-spacing: 0 !important; }",
    'th': "h1 { line-height: 1.35 !important; letter-spacing: 0 !important; } h2, h3 { line-height: 1.4 !important; letter-spacing: 0 !important; }",
    'de': "p, li, summary, dd, td { hyphens: auto; -webkit-hyphens: auto; hyphenate-limit-chars: 12 5 5; }",
}

LANG_CSS = """
.wk-langcode { white-space: nowrap; }
.wk-lang { box-sizing: border-box; width: min(520px, calc(100vw - 24px)); max-width: none; max-height: calc(100% - 24px); padding: 0; border: 0; border-radius: 20px; background: #fff; color: var(--ink); box-shadow: 0 12px 40px rgba(22, 24, 29, 0.25); }
.wk-lang::backdrop { background: rgba(22, 24, 29, 0.62); }
.wk-lang-in { display: flex; flex-direction: column; max-height: calc(100vh - 24px); max-height: calc(100dvh - 24px); overflow-y: auto; padding: 0 24px 22px; }
.wk-lang-h { display: flex; align-items: center; gap: 12px; padding: 18px 0 10px; position: sticky; top: 0; background: #fff; }
.wk-lang-h h2 { flex: 1 1 0; display: flex; align-items: center; gap: 10px; margin: 0; font-size: 24px; font-weight: 600; line-height: 1.2 !important; }
.wk-lang-h h2 svg { flex: none; color: var(--accent); }
.wk-lang-x { flex: none; display: flex; align-items: center; justify-content: center; width: 44px; height: 44px; margin-right: -10px; padding: 0; border: 0; border-radius: 50%; background: #F6F7EE; color: var(--ink); cursor: pointer; }
.wk-lang-x:hover { background: #E9ECD9; }
.wk-lang h3 { margin: 16px 0 2px; padding-top: 14px; border-top: 1px solid var(--line); font-size: 15px; font-weight: 600; line-height: 1.3 !important; color: #5d6269; }
.wk-lang ul { display: grid; grid-template-columns: 1fr 1fr; gap: 0 16px; margin: 0; padding: 0; list-style: none; }
.wk-lang a { display: flex; align-items: center; justify-content: flex-start; gap: 10px; min-height: 50px; padding: 0 12px; margin: 0 -12px; border-radius: 12px; font-size: 19px; font-weight: 500; line-height: 1.2; color: var(--ink); text-decoration: none; }
.wk-lang a:hover { background: #F6F7EE; color: var(--ink); }
.wk-lang a svg { flex: none; visibility: hidden; color: var(--accent); }
.wk-lang a[aria-current="true"] { color: var(--accent); font-weight: 600; }
.wk-lang a[aria-current="true"] svg { visibility: visible; }
@media (max-width: 420px) { .wk-lang ul { grid-template-columns: 1fr; } .wk-lang a { min-height: 48px; } }
"""

LANG_JS = """
(function () {
  var dlg = document.getElementById('wk-lang'); if (!dlg) return;
  var opener = null;
  document.querySelectorAll('[data-wk-langbtn]').forEach(function (b) {
    b.addEventListener('click', function () { opener = b; if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', ''); });
  });
  dlg.querySelector('.wk-lang-x').addEventListener('click', function () { dlg.close(); });
  dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener('close', function () { if (opener) opener.focus(); });
  /* a language picked by hand is remembered, and the visitor stays on the same page of the site */
  dlg.querySelectorAll('a[data-wk-lang]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      try { localStorage.setItem('wk-lang', a.getAttribute('data-wk-lang')); } catch (err) {}
      e.preventDefault();
      if (a.getAttribute('aria-current')) { dlg.close(); return; }
      location.href = a.href.split('#')[0] + location.hash;
    });
  });
})();
"""

# Runs first on the English page only. A language chosen by hand wins; otherwise the browser's language list decides.
DETECT_JS = """<script>
(function () {
  try {
    var have = %(have)s, saved = null, pick = null;
    try { saved = localStorage.getItem('wk-lang'); } catch (e) {}
    function match(t) {
      t = String(t || '').toLowerCase();
      if (t.indexOf('zh') === 0) return /hant|-tw|-hk|-mo/.test(t) ? 'zh-hant' : 'zh-hans';
      var p = t.split('-')[0]; if (p === 'in') p = 'id';
      return p === 'en' || have.indexOf(p) >= 0 ? p : null;
    }
    if (saved) pick = saved;
    else {
      var list = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language];
      for (var i = 0; i < list.length && !pick; i++) pick = match(list[i]);
    }
    if (pick && pick !== 'en' && have.indexOf(pick) >= 0) location.replace(pick + '/%(index)s' + location.search + location.hash);
  } catch (e) {}
})();
</script>
"""

GLOBE = '<svg width="24" height="24" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><circle cx="10" cy="10" r="7.5"></circle><path d="M2.5 10h15M10 2.5c2.4 2.2 2.4 12.8 0 15M10 2.5c-2.4 2.2-2.4 12.8 0 15"></path></svg>'
CHECK = '<svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 10.5l4 4 8-9"></path></svg>'
CLOSE = '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 4l10 10M14 4L4 14"></path></svg>'
TITLE_EN = 'Kimono Rental in Asakusa, Tokyo | Wakana Kimono Rental'
DESC_EN = 'Kimono rental 1 minute from Asakusa Station, from ¥3,980 with dressing included. Hair set, makeup and photo plans available. Book online.'


def esc(t):
    return t.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')


def url(code, here):
    """link from the page of language `here` to the page of language `code`"""
    if code == 'en':
        return '../' if here != 'en' else './'
    return ('../' if here != 'en' else '') + code + '/'


def dialog(code, T):
    groups = [[], [], []]
    for l in LANGS:
        cur = ' aria-current="true"' if l['code'] == code else ''
        groups[l['group']].append('<li><a href="%s" lang="%s" hreflang="%s" data-wk-lang="%s"%s><span>%s</span>%s</a></li>' % (
            url(l['code'], code), l['tag'], l['tag'], l['code'], cur, l['native'], CHECK))
    return ('<dialog id="wk-lang" class="wk-lang" aria-labelledby="wk-lang-t">\n<div class="wk-lang-in">\n'
            '<div class="wk-lang-h"><h2 id="wk-lang-t">' + GLOBE + esc(T('Language')) + '</h2>'
            '<button type="button" class="wk-lang-x" aria-label="' + esc(T('Close')) + '">' + CLOSE + '</button></div>\n'
            '<ul>' + ''.join(groups[0]) + '</ul>\n'
            '<h3>' + esc(T('Asia')) + '</h3>\n<ul>' + ''.join(groups[1]) + '</ul>\n'
            '<h3>' + esc(T('Europe')) + '</h3>\n<ul>' + ''.join(groups[2]) + '</ul>\n'
            '</div>\n</dialog>\n<script>' + LANG_JS + '</script>\n')


NOTE = re.compile(r'\{\{[^{}]*\}\}')   # {{note}} after a text tells two uses of the same English word apart; it never reaches the page


def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:70], s.count(a), n)
    return s.replace(a, b)


def build(code, tr, missing):
    L = BY[code]
    doc = open(SRC, encoding='utf-8').read()
    tab = tr.get(code, {})

    def T(t):
        if code == 'en':
            return t
        v = wki18n.lookup(tab, t)
        if v is None:
            missing.setdefault(code, set()).add(t)
            return t
        return v

    def trf(t, kind):
        if code == 'en':
            return NOTE.sub('', t)
        v = wki18n.lookup(tab, t)
        if v is None:
            missing.setdefault(code, set()).add(wki18n.norm(t))
            return NOTE.sub('', t)
        if kind != 'joined':
            assert '<' not in v and '>' not in v, (code, t, v)
        return v.replace('"', '&quot;') if kind in ('attr', 'js') else v

    if code == 'ja':   # Japanese home page: a price list (プランを選ぶ) in place of the "Two ways to start" cards
        doc, price_list = ja_home.apply(doc)

    # the language button in every header
    for a, b in ((' data-wk-langbtn aria-haspopup="dialog" aria-label="Language: English"', ' data-wk-langbtn aria-haspopup="dialog" aria-label="\x01"'),
                 ('<span class="wk-langcode">EN</span>', '<span class="wk-langcode">\x02</span>')):
        assert a in doc, a
        doc = doc.replace(a, b)
    doc = wki18n.walk(doc, trf)
    doc = doc.replace('<i></i></span></label>', '</span></label>')   # languages without a word for people after a number
    if code == 'ja':
        doc = rep(doc, ja_home.MARK, price_list)
        # furigana over the shop name in the hero
        doc = rep(doc, '<em style="font-style: normal; color: #7A9A14">和香菜</em>で、',
                  '<em style="font-style: normal; color: #7A9A14"><ruby>和香菜<rt>わかな</rt></ruby></em>で、')
    doc = doc.replace('aria-label="\x01"', 'aria-label="%s: %s"' % (esc(T('Language')), L['native'])).replace('\x02', L['short'])

    if code == 'ja':   # the Japanese page shows the shop name in kanji: 和香菜 big, its reading "Wakana" small beside it
        doc = rep(doc, '<span class="wm">Wakana</span><span class="ja" lang="ja">和香菜</span>',
                  '<span class="wm">和香菜</span><span class="ja" lang="en">Wakana</span>', 8)
        doc = rep(doc, 'family=Noto+Serif+JP:wght@500;800&text=Wakana%20Kimono%20Rental',
                  'family=Noto+Serif+JP:wght@500;800&text=Wakana%20Kimono%20Rental%E7%9D%80%E7%89%A9%E3%83%AC%E3%83%B3%E3%82%BF%E3%83%AB')
        doc = rep(doc, 'line-height: 1.3">Wakana</p>', 'line-height: 1.3">和香菜</p>')

    # language, dates and lists
    doc = rep(doc, '<!doctype html><html><head>', '<!doctype html><html lang="%s"><head>' % L['tag'])
    doc = rep(doc, "window.wkI18n = { lang: 'en', locale: 'en-GB', comma: ', ' };",
              "window.wkI18n = { lang: '%s', locale: '%s', comma: '%s' };" % (code, L['locale'], L['comma']))

    if code in ('ja', 'zh-hans', 'zh-hant'):   # no space between two sentences
        doc = rep(doc, '<strong style="font-weight: 600"></strong> ', '<strong style="font-weight: 600"></strong>')
        doc = rep(doc, '"full": " ', '"full": "')
    if code in ('vi', 'es'):                   # longer menu words: less space between them, and the menu button a little earlier
        doc = doc.replace('style="display: flex; gap: 4px 24px">', 'style="display: flex; gap: 4px 16px">')
        doc = rep(doc, '@media (max-width: 1120px) { .mainnav {', '@media (max-width: 1200px) { .mainnav {')

    # fonts and type rules
    css = LANG_CSS + ".pb-price { white-space: normal; }\n"
    if code != 'en':
        css += CSS['*'] + '\n' + CSS.get(code, '') + '\n'
    if code in FONT:
        assert doc.count(EN_FONT) >= 10
        doc = doc.replace(EN_FONT, FONT[code])
    if code == 'vi':   # Jost has no Vietnamese letters, so this page uses Be Vietnam Pro throughout
        doc = rep(doc, JOST_LINK, VI_LINK)
        doc = re.sub(r"\bJost\b(?=[,;])", "'Be Vietnam Pro'", doc)
        assert 'Jost' not in doc
    if code == 'th':
        doc = rep(doc, '<link rel="stylesheet" href="' + JOST_LINK + '">', '<link rel="stylesheet" href="' + JOST_LINK + '">\n<link rel="stylesheet" href="' + TH_LINK + '">')

    # the language dialog, before the end of the page
    doc = rep(doc, '</body></html>', '<style>' + css + '</style>\n' + dialog(code, T) + '</body></html>')

    # head: title, description and the links that tell search engines about the other languages
    title, desc = T(TITLE_EN), T(DESC_EN)
    me = BASE + ('' if code == 'en' else code + '/')
    head = ['<meta charset=utf-8>', '<!-- Built from src/ by src/build.py. Do not edit this page: change src/ and run the build (see README.md). -->', '<meta name="robots" content="noindex, nofollow">', '<title>%s</title>' % esc(title),
            '<meta name="description" content="%s">' % esc(desc), '<link rel="canonical" href="%s">' % me]
    for l in sorted(LANGS, key=lambda x: x['code'] != 'en'):
        head.append('<link rel="alternate" hreflang="%s" href="%s">' % (l['tag'], BASE + ('' if l['code'] == 'en' else l['code'] + '/')))
    head.append('<link rel="alternate" hreflang="x-default" href="%s">' % BASE)
    head += ['<meta property="og:type" content="website">', '<meta property="og:site_name" content="%s">' % esc(T('Wakana Kimono Rental')),
             '<meta property="og:title" content="%s">' % esc(title), '<meta property="og:description" content="%s">' % esc(desc),
             '<meta property="og:url" content="%s">' % me, '<meta property="og:locale" content="%s">' % L['og']]
    head += ['<meta property="og:locale:alternate" content="%s">' % l['og'] for l in LANGS if l['code'] != code]
    head += ['<link rel="icon" type="image/png" href="images/favicon.png">', '<link rel="apple-touch-icon" href="images/apple-touch-icon.png">']
    doc = rep(doc, '<!-- HEAD: title, description and language links are written by build.py -->', '\n'.join(head))
    if code == 'en':   # only the English page looks at the browser language
        have = json.dumps([l['code'] for l in LANGS if l['code'] != 'en'])
        doc = rep(doc, '</head><body>\n', '</head><body>\n' + DETECT_JS % dict(have=have, index=''))
    else:              # one folder down: pictures and the photography page are one level up
        doc = rep(doc, 'href="photography/"', 'href="../photography/%s/"' % code)   # the photography site in the same language
        doc = rep(doc, 'href="zaiko.css"', 'href="../zaiko.css"')
        doc = rep(doc, 'src="zaiko.js"', 'src="../zaiko.js"')
        doc = rep(doc, 'window.WKZ = {"base": ""', 'window.WKZ = {"base": "../"')
        n = len(re.findall(r'images/', doc))
        doc, k = re.subn(r'''(?<=["'(])images/''', '../images/', doc)
        assert n == k, (n, k)
    assert '\x00' not in doc and '\x01' not in doc and '\x02' not in doc
    return doc




# names, sizes and words inside the scripts that are the same in every language
KEEP_ENGLISH = {
    'en-GB', 'en-US',
    '#pb-opts .pb-detail', '#wk-menu a', '#wk-menu nav a', '(prefers-reduced-motion: reduce)', '.bookbar .primary', '148–157 cm', '155–165 cm',
    '160–165 cm', '160–170 cm', '165–170 cm', '168–176 cm', '170–175 cm', '175–180 cm', '180–185 cm', '185–190 cm', '190–195 cm', 'ArrowLeft',
    'ArrowRight', 'Asia/Tokyo', 'Content-Type', 'End', 'Google Maps', 'INPUT', 'Instagram', 'LL', 'No.', 'Our makeup tools, shot properly', 'POST',
    'Photo', 'Staff doing a guest’s makeup', 'Wakana', 'a=avail&t=', 'boyK', 'boyY', 'button', 'ftMan', 'ftOther', 'ftWoman', 'kidO', 'kidOH',
    'kidOY', 'kidsH', 'kidsK', 'makeupW', 'not saved', 'not sent', 'shopKimono', 'text/plain;charset=utf-8',
}


def photo():
    """src/photography/build.py"""
    import importlib.util
    sp = importlib.util.spec_from_file_location('photo_build', os.path.join(HERE, 'photography', 'build.py'))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def load():
    tr = {}
    for l in LANGS:
        if l['code'] != 'en':
            tr[l['code']] = json.load(open(os.path.join(HERE, 'translations', l['code'] + '.json'), encoding='utf-8'))
    return tr


if __name__ == '__main__':
    check = '--check' in sys.argv
    tr, missing, changed = load(), {}, []
    for l in LANGS:
        doc = build(l['code'], tr, missing)
        p = os.path.join(ROOT, '' if l['code'] == 'en' else l['code'], 'index.html')
        if open(p, encoding='utf-8').read() != doc:
            changed.append(l['code'])
            if not check:
                open(p, 'w', encoding='utf-8').write(doc)
    ph, pmissing = photo(), {}
    ptr = ph.load()
    for l in LANGS:
        c = l['code']
        doc = ph.build(c, sys.modules[__name__], tr.get(c, {}), ptr.get(c, {}), pmissing)
        d = os.path.join(ROOT, 'photography', '' if c == 'en' else c)
        p = os.path.join(d, 'index.html')
        if not os.path.exists(p) or open(p, encoding='utf-8').read() != doc:
            changed.append('photography/' + c)
            if not check:
                os.makedirs(d, exist_ok=True)
                open(p, 'w', encoding='utf-8').write(doc)
    for c, ks in sorted(pmissing.items()):
        print('photography', c, 'NOT TRANSLATED:', ks)
    for code, ks in sorted(missing.items()):
        real = sorted(ks - KEEP_ENGLISH)
        if real:
            print(code, 'NOT TRANSLATED:', real)
    if check:
        print('pages match src/' if not changed else 'pages that differ from src/: ' + ', '.join(changed))
        sys.exit(1 if changed else 0)
    print('written:', ', '.join(changed) or 'nothing changed')
