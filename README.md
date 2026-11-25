# KopiLens — frontend prototype

Immersive landing page for the KopiLens coffee-bean colour analysis system.
Pure HTML / CSS / JavaScript + GSAP. No backend, no build step.

## Run it

```bash
cd kopilens-prototype
python3 -m http.server 8000      # then open http://localhost:8000
```
(Opening `index.html` directly also works. The nav links point at your Flask routes —
`/`, `/analisis`, `/riwayat`, `/referensi` — so they only resolve inside the Flask app.)

## Structure

```
index.html            page markup (hero, A overview, B how it works, C categories, D footer)
css/style.css         all styles; live theme tokens live on :root (--ink, --accent, --big, --glow …)
js/main.js            THEMES data, roast transition timeline, parallax, scroll reveals, histogram demo
js/vendor/            gsap, ScrollTrigger, Lenis (smooth scroll) — bundled, no CDN needed
assets/fonts/         Cormorant Garamond (headings) + Jost (UI) as woff2
assets/beans/         bean imagery (see below)
```

## Replacing the bean images

The current beans are **procedurally rendered placeholders** (not photographs).
To use real photography, drop transparent-background PNGs in `assets/beans/` and update the
paths in the `THEMES` object at the top of `js/main.js`:

| key       | used for                                  | suggested size          |
|-----------|-------------------------------------------|-------------------------|
| `hero`    | the large centre image                    | ~1400 px wide, PNG/WebP |
| `sprites` | the small floating beans (two per roast)  | ~360 px                 |
| tile / card images are `<img>` tags in `index.html` (`*-card.png`) | | ~700 px |

## Changing copy, colours, categories

Everything per-roast is in `THEMES` in `js/main.js`: headline lines, description, traits,
ring text, colour tokens (`vars`) and the background class. Backgrounds are the `.bg-green`,
`.bg-light`, `.bg-medium`, `.bg-dark` gradients in `css/style.css`.

## Porting into the Flask project

1. Copy `css/`, `js/`, `assets/` into `web/static/`.
2. Copy `index.html` to `web/templates/` and swap local paths for `url_for`, e.g.
   `href="css/style.css"` → `href="{{ url_for('static', filename='css/style.css') }}"`
   (same for the scripts and the `assets/…` image paths in the HTML).
3. In `js/main.js` the `assets/beans/…` paths in `THEMES` and `css/style.css` font paths are
   relative; if you serve from `/static/`, change the JS ones to `/static/assets/beans/…`
   (CSS font URLs stay correct because they are relative to the stylesheet).
4. The existing `style.css` in `web/static/css/` is used by the other pages — keep this one
   under a different name (e.g. `home.css`) so the dashboard pages are unaffected.
5. Overview numbers are demo values. Bind them in the template, e.g.
   `data-count="{{ total_analisis }}"` on the first `.num`, and the reference-dataset count on the second.

## Notes

- Respects `prefers-reduced-motion` (no smooth scroll, no idle motion, instant reveals).
- Keyboard: ← / → switch roast while the hero is in view. Touch: swipe left/right on the hero.
- The histogram in section B uses synthetic distributions; similarity is a real histogram
  intersection computed in the browser, purely illustrative.
