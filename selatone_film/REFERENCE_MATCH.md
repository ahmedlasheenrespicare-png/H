# Sela Tone reference-based motion

Built from the user-provided ListMySaaS video at `assets/user_reference/listmysaas-launch.mp4`. The reference is 1280×720 at 60 fps and about 30.06 seconds; this adaptation uses the requested 1920×1080, 30 fps and 30-second video. The motion, arrangement and cuts are recreated in 2D, not traced frame by frame. The supplied Sela Tone logo replaces the reference mascot; Arabic copy and known phone number replace ListMySaaS wording, and interface and charts are illustrative rather than real product pages or statistics. The music is the previously provided Sela Tone track, not extracted reference audio; confirm permission before public use.

Render with:
```
cd selatone_film
npm ci
npx remotion render src/selatone-reference-motion.jsx SelaToneReferenceMotion ../deliverables/selatone_reference_matched.mp4 --codec h264
```
`deliverables/selatone_reference_matched_check.jpg` contains actual frames at 3, 15 and 27 seconds.
