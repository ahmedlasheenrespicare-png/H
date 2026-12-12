# Reference reel revision

The supplied reference was reviewed at one-second intervals alongside the prior portrait reel. This revision adds the intro title, search/grid interlude, staged progress, queue and highlighted final state, shifts the UI sequence and outro closer to the reference, and enlarges the moving Sela Tone logo from 170 to 300 composition pixels. It is a portrait re-composition and an approximate 2D reconstruction, not an exact frame-for-frame match. The interfaces and graphics are illustrative. The existing music remains, rather than reference audio.

Output: 1080×1920, 30 fps, 900 video frames, H.264/AAC. The user-supplied reference is `assets/user_reference/listmysaas-launch.mp4`.

Re-render:
```
cd selatone_film
npm ci
npx remotion render src/selatone-reference-reel-v2.jsx SelaToneReferenceReelV2 ../deliverables/selatone_reel_matched_v2.mp4 --codec h264
```
A contact sheet of actual output frames is `deliverables/selatone_reel_matched_v2_check.jpg`.
