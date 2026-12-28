"""Japanese home page only: the "Two ways to start" cards are replaced by a price list, プランを選ぶ.

Every price is read from the plan builder's own data in the English source, so the list and the builder never disagree.
Each kimono card is a link to #plans that adds one person of that kind with that kimono already chosen
(data-plan-who / data-plan-pick, handled in the plan builder script).
"""
import re

START = '<h2 style="margin: 0; font-size: 38px; font-weight: 500; line-height: 1.1; letter-spacing: -0.01em">Two ways to start</h2>'
MARK = '<!--price-list-->'
END = '<a class="gbar" href="#contact" data-ct-group>'


def prices(doc):
    m = re.search(r'var BASE = (\d+), MAXEACH = 20, INS = (\d+);', doc)
    base, ins = int(m.group(1)), int(m.group(2))
    kim = {k: int(p) for k, p in re.findall(r"\n    (\w+): \{ n: (?:'[^']*'|\"[^\"]*\"), p: (\d+),", doc)}
    opt = {k: int(p) for k, p in re.findall(r"\{ k: '(acc|hair|makeupW)', n: '[^']*',.*?, p: (\d+),", doc)}
    studio = int(re.search(r"\{ k: 'studio', n: '[^']*', d: '[^']*', p: (\d+),", doc).group(1))
    person = re.search(r"var PERSON = '(<svg.*?</svg>)';", doc).group(1)
    for k in ['komon', 'yukata', 'lace', 'silk', 'hakama', 'furisode', 'mens', 'kidsK', 'boyK', 'boyY', 'kidsH']:
        assert k in kim, k
    assert set(opt) == {'acc', 'hair', 'makeupW'}, opt
    return base, ins, kim, opt, studio, person


def yen(n):
    return '¥{:,}'.format(n)


CSS = """
.jpp { display: flex; flex-direction: column; gap: 30px; }
.jpp-head { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 12px 32px; }
.jpp-head h2 { margin: 0; font-size: 38px; font-weight: 600; line-height: 1.15; }
.jpp-from { margin: 0; display: flex; align-items: baseline; gap: 6px; font-size: 18px; font-weight: 600; line-height: 1; }
.jpp-from b { font-size: 52px; font-weight: 600; line-height: 1; letter-spacing: -0.01em; color: #5A7410; }
.jpp-facts { list-style: none; margin: -14px 0 0; padding: 0; display: flex; flex-wrap: wrap; gap: 8px; }
.jpp-facts li { display: flex; align-items: center; gap: 6px; min-height: 36px; padding: 0 14px; border-radius: 999px; background: #fff; font-size: 15px; font-weight: 600; line-height: 1.3; }
.jpp-facts svg { flex: none; color: #5A7410; }
.jpp-cat { display: flex; flex-direction: column; gap: 14px; }
.jpp-cat-h { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 14px; padding-bottom: 10px; border-bottom: 2px solid #16181d; }
.jpp-cat-h h3 { margin: 0; font-size: 26px; font-weight: 600; line-height: 1.2; }
.jpp-cat-h p { margin: 0; font-size: 15px; line-height: 1.5; color: #474b52; }
.jpp-grid { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 14px; }
.jpp-card { box-sizing: border-box; height: 100%; display: flex; flex-direction: column; gap: 3px; padding: 10px 10px 14px; border: 1.5px solid transparent; border-radius: 14px; background: #fff; color: #16181d; text-decoration: none; }
.jpp-card:hover { border-color: #5A7410; color: #16181d; }
.jpp-card:focus-visible { outline: 3px solid #5A7410; outline-offset: 2px; }
.jpp-card .pb-ph { aspect-ratio: 3 / 4; margin-bottom: 8px; }
.jpp-n { font-size: 18px; font-weight: 600; line-height: 1.3; }
.jpp-p { font-size: 22px; font-weight: 600; line-height: 1.25; color: #5A7410; }
.jpp-t { font-size: 13.5px; line-height: 1.4; color: #5d6269; }
.jpp-d { margin-top: 4px; font-size: 14px; line-height: 1.5; color: #5d6269; }
.jpp-go { margin-top: auto; padding-top: 8px; display: flex; align-items: center; gap: 2px; font-size: 14.5px; font-weight: 600; color: #5A7410; }
.jpp-ex { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.jpp-ex-h { font-size: 14px; font-weight: 600; color: #474b52; margin-right: 4px; }
.jpp-ex span.x { display: inline-flex; flex-wrap: wrap; align-items: baseline; gap: 2px 8px; padding: 8px 14px; border-radius: 10px; background: rgba(255, 255, 255, 0.65); font-size: 15px; line-height: 1.4; }
.jpp-ex span.x b { font-size: 17px; font-weight: 600; color: #16181d; white-space: nowrap; }
.jpp-opts { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 12px; }
.jpp-opt { box-sizing: border-box; height: 100%; display: flex; align-items: center; gap: 14px; padding: 12px 16px 12px 12px; border-radius: 14px; background: #fff; }
.jpp-opt img, .jpp-opt .ic { flex: none; width: 64px; height: 64px; border-radius: 10px; object-fit: cover; }
.jpp-opt .ic { display: flex; align-items: center; justify-content: center; background: #EEF3C9; color: #5A7410; }
.jpp-opt .t { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.jpp-opt .t b { font-size: 17px; font-weight: 600; line-height: 1.35; }
.jpp-opt .t span { font-size: 14px; line-height: 1.45; color: #5d6269; }
.jpp-opt .t a { font-size: 14px; font-weight: 600; color: #16181d; }
.jpp-opt .p { flex: none; text-align: right; display: flex; flex-direction: column; align-items: flex-end; gap: 4px; }
.jpp-opt .p b { font-size: 21px; font-weight: 600; line-height: 1.2; color: #5A7410; white-space: nowrap; }
.jpp-tag { display: inline-block; padding: 1px 8px; border-radius: 999px; background: #FFE9C2; color: #6E3F00; font-size: 12.5px; font-weight: 600; line-height: 1.6; white-space: nowrap; }
.jpp-tag.rec { background: #C3D825; color: #16181d; }
.jpp-foot { display: flex; flex-wrap: wrap; align-items: center; gap: 14px 28px; }
.jpp-cta { display: flex; align-items: center; justify-content: center; min-height: 58px; padding: 0 34px; border-radius: 12px; background: #5A7410; color: #fff; font-size: 18px; font-weight: 600; text-decoration: none; }
.jpp-cta:hover { background: #4A600C; color: #fff; }
.jpp-help { flex: 1 1 460px; min-width: 0; box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: center; gap: 12px 16px; padding: 14px 16px; border-radius: 14px; background: #fff; border: 2px solid #C3D825; }
.jpp-help .ic { flex: none; width: 52px; height: 52px; border-radius: 12px; background: #EEF3C9; color: #5A7410; display: flex; align-items: center; justify-content: center; }
.jpp-help p { flex: 1 1 220px; min-width: 0; margin: 0; display: flex; flex-direction: column; gap: 2px; }
.jpp-help p b { font-size: 19px; font-weight: 600; line-height: 1.35; color: #16181d; }
.jpp-help p span { font-size: 15px; line-height: 1.5; color: #474b52; }
.jpp-help-go { flex: none; display: flex; align-items: center; gap: 4px; min-height: 46px; padding: 0 14px 0 18px; border: 1.5px solid #16181d; border-radius: 999px; color: #16181d; font-size: 16px; font-weight: 600; text-decoration: none; white-space: nowrap; }
.jpp-help-go:hover { background: #16181d; color: #fff; }
@media (max-width: 1000px) {
  .jpp-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 600px) {
  .jpp { gap: 26px; }
  .jpp-head h2 { font-size: 30px; }
  .jpp-from b { font-size: 42px; }
  .jpp-facts { margin-top: -12px; }
  .jpp-facts li { min-height: 32px; padding: 0 12px; font-size: 14px; }
  .jpp-cat-h h3 { font-size: 22px; }
  .jpp-cat-h p { font-size: 14px; }
  .jpp-grid { gap: 8px; }
  .jpp-card { padding: 6px 6px 10px; border-radius: 12px; }
  .jpp-card .pb-ph { margin-bottom: 6px; }
  .jpp-card .pb-ph small { font-size: 11px; }
  .jpp-card .pb-ph em { font-size: 12px; }
  .jpp-card .pb-ph svg { width: 30px; height: 38px; }
  .jpp-n { font-size: 15px; }
  .jpp-p { font-size: 18px; }
  .jpp-t { font-size: 12px; }
  .jpp-d { display: none; }
  .jpp-go { padding-top: 4px; font-size: 13.5px; }
  .jpp-go .l { display: none; }
  .jpp-ex span.x { font-size: 14px; padding: 7px 12px; }
  .jpp-ex span.x b { font-size: 16px; }
  .jpp-opts { grid-template-columns: minmax(0, 1fr); gap: 8px; }
  .jpp-opt { gap: 12px; padding: 10px 12px 10px 10px; }
  .jpp-opt img, .jpp-opt .ic { width: 56px; height: 56px; }
  .jpp-opt .t b { font-size: 16px; }
  .jpp-opt .t span { font-size: 13px; }
  .jpp-opt .p b { font-size: 19px; }
  .jpp-cta { width: 100%; }
  .jpp-help { padding: 14px; }
  .jpp-help .ic { width: 44px; height: 44px; }
  .jpp-help p { flex-basis: 0; }
  .jpp-help p b { font-size: 17px; }
  .jpp-help p span { font-size: 14px; }
  .jpp-help-go { width: 100%; justify-content: center; }
}
"""

CHEV = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3.5L10.5 8 6 12.5"></path></svg>'
TICK = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8.5l3.2 3L13 4.5"></path></svg>'
SHOP = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M4 9.5L5.5 4h13L20 9.5"></path><path d="M5 9.5V20h14V9.5"></path><path d="M4 9.5h16"></path><path d="M10 20v-5h4v5"></path></svg>'
SHIELD = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v5.5c0 4.4-3 8-7 9.5-4-1.5-7-5.1-7-9.5V6z"></path><path d="M8.8 12l2.2 2.2 4.2-4.4" stroke-linecap="round"></path></svg>'


def section(doc):
    base, ins, kim, opt, studio, person = prices(doc)
    P = lambda k: base + kim[k]

    def card(who, k, name, desc, ph=None):
        return ('<li><a class="jpp-card" href="#plans" data-plan-who="%s" data-plan-pick="%s">'
                '<span class="pb-ph" aria-hidden="true">%s<em>%s</em></span>'
                '<b class="jpp-n">%s</b><span class="jpp-p">+%s</span><span class="jpp-t">合計 %s</span><span class="jpp-d">%s</span>'
                '<span class="jpp-go"><span class="l">このプランで</span>選ぶ%s</span></a></li>') % (who, k, person, ph or name, name, yen(kim[k]), yen(P(k)), desc, CHEV)

    def cat(title, note, cards, examples=''):
        return ('<div class="jpp-cat"><div class="jpp-cat-h"><h3>%s</h3><p>%s</p></div>'
                '<ul class="jpp-grid">%s</ul>%s</div>') % (title, note, ''.join(cards), examples)

    def ex(items):
        return ('<p class="jpp-ex"><span class="jpp-ex-h">組み合わせ例（合計）</span>' +
                ''.join('<span class="x">%s<b>%s</b></span>' % (t, yen(v)) for t, v in items) + '</p>')

    hair, mk, acc = opt['hair'], opt['makeupW'], opt['acc']
    women = cat('女性', '基本料金 %s（着付け込み）に、お着物ごとの料金をプラス。' % yen(base), [
        card('aw', 'komon', '小紋', '普段着の着物。軽くて歩きやすい'),
        card('aw', 'yukata', '浴衣', '夏向けの軽い木綿の着物'),
        card('aw', 'lace', 'レース着物', 'レースを重ねた、やわらかな印象'),
        card('aw', 'silk', '正絹', '絹100%。深みのある光沢'),
        card('aw', 'hakama', '袴', '着物に袴を合わせた装い'),
        card('aw', 'furisode', '振袖', '長い袖の、華やかな一着'),
    ], ex([
        ('小紋＋ヘアセット', P('komon') + hair),
        ('レース着物＋ヘアセット＋小物使い放題', P('lace') + hair + acc),
        ('振袖＋ヘアセット＋メイク', P('furisode') + hair + mk),
    ]))
    men = cat('男性', '基本料金 %s（着付け込み）に、お着物ごとの料金をプラス。' % yen(base), [
        card('am', 'mens', '男性用着物', '落ち着いた色の定番'),
        card('am', 'yukata', '浴衣', '夏向けの軽い木綿の着物'),
        card('am', 'hakama', '袴', '着物に袴を合わせた、きちんとした装い'),
    ], ex([
        ('男性用着物', P('mens')),
        ('カップル（小紋＋男性用着物）', P('komon') + P('mens')),
        ('カップル（小紋＋男性用着物）＋スタジオ撮影', P('komon') + P('mens') + studio),
    ]))
    kids = cat('お子様', '身長150cm未満。基本料金 %sに、お着物ごとの料金をプラス。' % yen(base), [
        card('cw', 'kidsK', '着物（女の子）', '女の子サイズの着物'),
        card('cm', 'boyK', '着物（男の子）', '男の子サイズの着物'),
        card('cm', 'boyY', '浴衣（男の子）', '男の子サイズの浴衣'),
        card('cm', 'kidsH', '袴（男の子）', '袴付きのきちんとした装い'),
    ])

    def orow(pic, title, sub, price, unit, tag=''):
        return ('<li class="jpp-opt">%s<span class="t"><b>%s</b><span>%s</span></span>'
                '<span class="p"><b>%s</b>%s</span></li>') % (pic, title, sub, price, tag or ('<span class="jpp-tag">%s</span>' % unit if unit else ''))

    img = lambda f: '<img src="images/%s.jpg" alt="" width="64" height="64" loading="lazy">' % f
    opts = ('<div class="jpp-cat"><div class="jpp-cat-h"><h3>オプション</h3><p>ご予約時に追加できます。料金は1名様あたりです。</p></div><ul class="jpp-opts">' +
            orow(img('st-hair'), 'ヘアセット', '着物に合わせてセット。髪型は当日スタッフと選べます。', yen(hair), '女性・女の子') +
            orow(img('st-makeup'), 'メイク', '店内でスタッフが仕上げるナチュラルメイク。', yen(mk), '女性・女の子') +
            orow(img('g11'), '小物使い放題', 'バッグ・髪飾り・帯締め・帯揚げ・伊達衿を自由に。', yen(acc), '女性・女の子') +
            orow('<span class="ic">' + SHIELD + '</span>', '着物保険', '食事や散策中の汚れも安心。グループ全員で加入します。', yen(ins), '', '<span class="jpp-tag rec">おすすめ</span>') +
            orow(img('studio-sample'), '写真撮影', '店内スタジオ撮影から、カメラマン同行の撮影まで。<a href="#photo-plan">フォトプランを見る</a>',
                 yen(studio) + '〜', '1グループ') +
            '</ul></div>')

    head = ('<div class="jpp-head"><h2 id="plan-list">プランを選ぶ</h2>'
            '<p class="jpp-from"><span>1名様</span><b>%s</b><span>〜</span></p></div>'
            '<ul class="jpp-facts">%s</ul>') % (yen(base), ''.join('<li>%s%s</li>' % (TICK, t) for t in ['着付け込み', '着物・帯・草履・バッグ付き', '手ぶらでOK', '所要時間 約1時間']))
    foot = ('<div class="jpp-foot"><a class="jpp-cta" href="#plans">プランを組み立てて予約する</a>'
            '<div class="jpp-help"><span class="ic">' + SHOP + '</span>'
            '<p><b>迷ったら「お店で決める」でもOK</b><span>ご来店後に、スタッフと一緒に着物を選べます。</span></p>'
            '<a class="jpp-help-go" href="#first-time">はじめての方へ' + CHEV + '</a></div></div>')
    return '<style>' + CSS + '</style>\n<div class="jpp">' + head + women + men + kids + opts + foot + '</div>\n'


def apply(doc):
    """take out the English "Two ways to start" block; returns the page with a mark in its place, and the Japanese price list to put there"""
    i = doc.find(START)
    assert i > 0 and doc.count(START) == 1
    j = doc.find(END, i)
    assert j > i and j - i < 5000
    return doc[:i] + MARK + doc[j:], section(doc)
