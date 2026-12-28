# Wakana mock site

Test version of the Wakana kimono rental website (和香菜 浅草店), in 12 languages, connected to a booking sheet in Google Sheets. It is not the real site yet, and search engines are asked not to list it (`noindex`).

## サイトを直すとき

**`index.html` と `ja/` `ko/` などの中のページは、直接直さないでください。** `src/` から自動で作っているので、次に作り直したときに消えます。

1. `src/page.html`（英語のページ）を直す。デザイン、料金、動きは、ここを直すと12言語全部に反映されます。
2. 文章を足した、または変えたときは、`src/translations/` の11言語のファイルに訳を入れる。形は `"英語の文": "訳"` です。
3. 次を実行する。12言語のページができ、訳が足りない文があれば表示されます。

```
python3 src/build.py
```

撮影専門サイト（`photography/`）も同じ仕組みです。`src/photography/page.html` と `src/photography/translations/` を直して、同じコマンドを実行してください。

公開中のページと `src/` が合っているかだけを調べるときは、`python3 src/build.py --check` を使います。Python 3だけで動きます。

## Files

| Path | What it is |
|---|---|
| `src/page.html` | The page in English: text, layout, prices and scripts. Pages switch with `#first-time`, `#photo-plan`, `#plans`, `#book` and so on. |
| `src/translations/<lang>.json` | English text → translation, one file per language |
| `src/build.py` | Writes the 12 pages. Fonts, language menu, titles, descriptions and small per-language layout rules are here. |
| `src/wki18n.py` | Finds the texts in the page, including those inside the scripts |
| `src/ja_home.py` | The price list that only the Japanese home page has |
| `index.html`, `<lang>/index.html` | Built pages. Do not edit. |
| `src/photography/` | The photography site, in the same way: `page.html` (English), `translations/<lang>.json`, `build.py` (fonts and layout rules per language). `src/build.py` runs it too. |
| `photography/index.html`, `photography/<lang>/index.html` | Built pages of the photography site. Do not edit. |
| `photography/img/` | Photos and logos of the photography site |
| `images/`, `zaiko.js`, `zaiko.css` | Photos, and the kimono stock list data |

Notes on texts:

- `{0}` and `{N}` are filled in by the scripts, and `<1>…</1>` marks a link or bold text. Keep them in the translation.
- `{{note}}` after an English text tells two uses of the same words apart, for example `Yes{{hair set}}` and `Yes{{larger guests}}`. It never reaches the page.

## 本番に移すとき

- 空き状況の「〇 残りわずか」は、テスト用のアドレス（github.io）ではランダムの見本です。本番のアドレスでは、自動で実際の残り（女性3名まで）に変わります。`src/page.html` の `SAMPLE` を見てください。
- `src/build.py` の `BASE` を本番のアドレスに変え、`noindex` を外します。

## Booking

The pages send bookings to a Google Apps Script web app, which checks that there is still room, saves the booking to the sheet and sends the confirmation email. The script is not in this repository.

Against bots, every look at the free times brings a ticket that works once and only after a few seconds. A booking or a contact message is taken only with a ticket (`wkAv.post` in `src/page.html`), and the script also limits how many bookings and messages it takes.
