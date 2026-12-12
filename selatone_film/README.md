# Sela Tone | Product film

A standalone Remotion composition, 1920×1080, 60fps, 15s, H.264. No product UI or unverified technical claims. The hearing-aid artwork and three illustrated scenes are existing conceptual assets, not verified photographs of a specific Sela Tone product or clinic. The logo, contact number and branch names come from the existing Sela Tone materials. Music is the user-supplied track; confirm licensing before public use.

## Storyboard
- 0–3.3s: hearing aid artwork emerges against a deep teal glow; «التفاصيل تصنع الفرق».
- 3–6.5s: illustrative care scene; «رعاية أقرب إليك».
- 6.2–9.7s: illustration of connection; «لحظات تستحق أن تُسمع».
- 9.3–12.7s: illustrated human moment; «قريب من كل لحظة».
- 12.3–15s: Sela Tone logo, booking CTA, known telephone and branch names.

Scenes overlap with fades, subtle image motion, no voiceover. The MP4, poster and contact sheet are rendered from this composition.

## Reproduce
```sh
cd selatone_film
npm ci
npx remotion render src/index.jsx SelaToneFilm ../deliverables/selatone_product_film.mp4 --codec h264 --concurrency 2
npx remotion still src/index.jsx SelaToneFilm ../deliverables/selatone_product_poster.png --frame 820
```
Source assets are copied into `public/`: `reel_hearing_cutout.png`, `story_care.png`, `story_connection.png`, `story_laughter.png`, `logo_clean_transparent.png`, `Cairo-Variable.ttf`, `universfield-inspiring-technology-143015.mp3`. Original versions are in the repository's `assets/`, `deliverables/`, and `fonts/` directories. The artwork is 2D with motion, not true 3D. 
