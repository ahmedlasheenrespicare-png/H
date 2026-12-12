# Sela Tone minimal film — closer reference adaptation

20 seconds, 1920×1080, 60 fps, H.264, silent. The camera language, three-item results list, wall, carousel, phone, type cuts and outro were adjusted toward the supplied reference. The results are phrases numbered 01–03, not measured scores. Visual timing uses the approved nominal two-second grid, not detected music beats. This is a 2D/3D CSS reconstruction, not a frame-by-frame copy.

Six AI-generated conceptual stills in `assets/concept_*.jpg` show imagined people and situations, not photographs of actual Sela Tone staff, customers, branches or products. Images repeat in the 15-tile wall. The stills replace the user-requested real clips temporarily and can be swapped for user-owned media later. The film has no music, SFX or audio normalization; no beat/drop analysis is possible without a licensed track. The displayed interface and information panel are illustrative.

`index-v2.html` is the seekable composition; it depends on the assets folder. All frame states are derived from `window.seek(t)`, which waits for image decoding. `render-v2.cjs` uses Playwright to capture three subframes per output frame at t−1/240, t, and t+1/240, then ffmpeg blends them using `tmix` and encodes 60fps. Forty half-second probe frames were reviewed before render and 20 frames extracted from the final video were checked.

```
cd selatone_minimal_film
npm ci
CHROME=/path/to/chromium HTML=index-v2.html node render-v2.cjs --probe
CHROME=/path/to/chromium FFMPEG=/path/to/ffmpeg HTML=index-v2.html OUTPUT=../deliverables/selatone_minimal_silent_v2.mp4 node render-v2.cjs
```
