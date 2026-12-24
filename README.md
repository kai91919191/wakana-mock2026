# Wakana mock site

Test version of the Wakana kimono rental website (和香菜 浅草店), used to try out the booking page and its link to Google Sheets before it goes on the real site.

- Not the real site. Search engines are asked not to list it (`noindex`).
- `index.html` is the whole site; pages switch with `#first-time`, `#photo-plan`, `#plans`, `#book`.
- `images/` holds the photos and drawings.
- `#kimonos` is the kimono stock list. Its items are in `zaiko.js`, its styles in `zaiko.css` and its pictures in `images/zaiko/` (one per kimono, named by the 4-digit number, with a larger copy in `images/zaiko/large/`). They come from the stock sheet 着物在庫管理_写真入り. The words on the page are in each language's `index.html`.
