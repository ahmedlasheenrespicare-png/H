# Sela Tone mascot film – adapted brief

1920×1080, 30 fps, 900 frames (30.0 seconds of video), H.264 with the user-provided music, no narration. Browser and chart are illustrative, not an actual site or real statistics. Contact details were supplied previously. Music licensing should be confirmed before publication.

Timeline: 0–3.0s mascot and rising illustrative chart; 3–9s Sela Tone mock interface and audience-style labels; 9–15.1s dark blurred icons and mascot; 15.1–21.1s mock browser, button, curved arrow and contact card; 21.1–27.1s Sela Tone name and tagline with mascot; 27.1–30s end card with pulsing booking CTA. The last beat ends at 30s to respect the requested total duration, rather than 30.1s. Text is adapted for Sela Tone; a free offer and unverified website/domain are not invented. The mascot is original illustration, not an official Sela Tone mascot. The Arabic fallback font is Cairo; Latin uses Poppins and Inter. Small background particles use seeded values, all animation is frame driven; camera is static.

## Render
```
cd selatone_film
npm ci
npx remotion render src/selatone-launch-faithful.jsx SelaToneFaithful ../deliverables/selatone_launch_faithful.mp4 --codec h264
```
Source: `src/selatone-launch-faithful.jsx` and `.css`. Contact sheet `deliverables/selatone_launch_faithful_check.jpg` contains frames at 1.5, 3, 6, 11, 15, 18, 24, 27 and 28.5 seconds, extracted from the rendered MP4.
