# Sela Tone launch animation

Adapted from the requested mascot-led motion brief for Sela Tone. 1920×1080, 30fps, 900 frames (30 seconds). The square mascot is an original illustrative graphic, not an official brand mascot. Teal/gold reflects the provided brand assets. Panels and charts are conceptual motion graphics, not screenshots, real data, or claims about a website. No invented free offer or domain is presented. The hearing-aid image is conceptual, not a verified product photo. The user's supplied music is used without narration; confirm its license before publishing.

## Timeline
0–3s: friendly mascot, illustrative sound journey chart. 3–9s: Sela Tone and conceptual service cards. 9–14.9s: hearing-aid illustration. 14.9–21.1s: booking and previously supplied branch information. 21.1–26.8s: tagline. 26.8–30s: logo and booking CTA. Static camera; all animation is deterministic and frame-driven, using ease-out quadratic transitions; no randomness is used. Sources are in `src/selatone-launch.jsx`, `src/selatone-launch.css` and `public/`.

## Render
```
cd selatone_film
npm ci
npx remotion render src/selatone-launch.jsx SelaToneLaunch ../deliverables/selatone_launch_30s.mp4 --codec h264
```
Contact sheet: extract frames 90, 450, 810 (10%, 50%, 90%) from the MP4. Uses the existing Cairo font, logo, hearing-aid concept, service icons and user-provided audio in `public/`.
