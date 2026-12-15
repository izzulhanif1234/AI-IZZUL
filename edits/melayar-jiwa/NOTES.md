# Concert Melayar Jiwa II #REBORN — Promo (9:16)

Hype motion-graphics promo for the concert, 1080x1920, 30 fps, 32 s.
**No music, no sound effects** (the render has no audio track).

Build: `cd hf && npm run render` (or `npx --yes hyperframes@0.8.155 render -q delivery -o ../final/<name>.mp4`).
Everything is in `hf/index.html`: scenes are `<section class="clip">` with GSAP on the root timeline;
shake / RGB split / flashes / glitch bars / speed lines are driven from the `HITS`, `FLASH`,
`GLITCH`, `SPEED`, `WHIP` lists in the script.

## Order
| Time | Scene |
|---|---|
| 0–2.7 | FROM HEARTBREAK (crack splits the word) → TO HYPE |
| 2.4–6.3 | Logo slam with RGB ghosts, crest, light sweep, tagline |
| 6.2–7.6 | THE LINEUP over scrolling outline rows |
| 7.6–15.2 | Camera over the lineup cutout: 01 XJX → 02 IQBAL → 03 SEKUMPULAN ORANG GILA → ONE NIGHT ONLY |
| 15.2–19.7 | 19.12.26 · SATURDAY · 8:00 PM · PANGGUNG BANGSAWAN MELAKA · "SABTU INI!" stamp |
| 19.6–23.1 | Seat map rebuilt in CSS: upper floor SOLD OUT stamps, MMH 1 bar drains to 30% LEFT |
| 23–26 | Ticket price: MMH 1 RM128, BASTM RM88, atome / SPayLater |
| 25.9–32 | GRAB YOUR TICKETS NOW + QR, URL, date/venue, dresscode, sponsors |

## Assets (`hf/assets`)
- `src/` — the three posters as supplied.
- `img/lineup.png` — artists cut out of the lineup poster (rembg isnet-general-use, holes filled).
- `img/logo.png` — logo keyed from the poster, soft plate kept behind MELAYAR (its fill is see-through in the art).
- `img/qr.svg` — regenerated QR for `https://www.ilassotickets.com/melayarjiwa2` (the URL the poster QR decodes to); verified it scans from the rendered video.
- `img/sponsors.png`, `crest.png`, `pay-*.png` — cropped/keyed from the posters.
- Fonts: Anton, Oswald, Barlow Condensed (@fontsource, OFL).

"SABTU INI!" assumes the video is posted the same week as 19.12.26 (edit `#s5-stamp`).
