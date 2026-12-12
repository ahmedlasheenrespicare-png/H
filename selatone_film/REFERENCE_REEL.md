# Sela Tone reference reel

Vertical re-layout of the reference-based film: 1080×1920, 30 fps, 900 video frames, H.264/AAC. Scenes are re-composed for portrait rather than a center crop. The logo replaces the reference mascot. The interface and charts are illustrative, not a real website or real data. Audio is the previously supplied music, without voiceover; confirm licensing before public use.

```
cd selatone_film
npm ci
npx remotion render src/selatone-reference-reel.jsx SelaToneReferenceReel ../deliverables/selatone_reference_reel.mp4 --codec h264
```
The contact sheet is extracted from the rendered MP4 at frames 90, 180, 300, 390, 450, 570, 660 and 810.
