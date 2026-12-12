# Sela Tone minimal film — silent provisional version

A 20-second 1920×1080, 60fps silent H.264 film, adapted from the user-provided visual reference. The storyboard uses a *nominal* 120 BPM grid: 0–2 hook; 2–4 illustrative care image and button; 4–6 image wall and scan line; 6–8 three selected images; 8–10 large phrase; 10–12 image carousel; 12–14 phone and flipping information panel; 14–16 large words; 16–18 three-word ticker; 18–20 logo and fade.

This is a temporary version using existing conceptual illustrations, not real clinic/product photographs or actual UI. The character pictures and care scenes in `assets/` derive from the repository's previously produced illustrative materials. The wall repeats some images; there are not 10–20 real video clips. Their replacement with user-owned footage is pending. No real statistics are invented. There is no audio, no SFX, no LUFS normalization, and no claim of synchronizing to an actual song or detecting a drop. The circular wipe at 4 seconds is a visual transition on the nominal grid.

## Reproduce
`index.html` is the single, seekable composition; dependencies are images/font in `assets/`. `window.seek(t)` sets the frame deterministically and awaits image decodes. The static graphic assets do not use extracted video frames. Before full render 40 preview images at half-second intervals were examined.

```
cd selatone_minimal_film
npm ci
# FFMPEG must point to an ffmpeg build with libx264; CHROME to a Chromium binary
CHROME=/path/to/chromium FFMPEG=/path/to/ffmpeg node render.cjs --probe
CHROME=/path/to/chromium FFMPEG=/path/to/ffmpeg node render.cjs
```
The Playwright renderer captures three subframes per output frame at t−1/240, t and t+1/240 seconds, blends them with ffmpeg `tmix`, and encodes 60fps H.264. `deliverables/selatone_minimal_silent_contact.jpg` shows 20 frames extracted from the completed MP4.
