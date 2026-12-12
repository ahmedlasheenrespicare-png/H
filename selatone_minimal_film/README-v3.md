# Sela Tone minimal film — reference timing pass

The user-provided 20-second reference was compared at 0.5-second intervals. This version moves the carousel to 8–12 seconds as in the reference (rather than 10–12 in the initial provisional storyboard), uses a centered illustrative mock interface with a typed phrase, circular wipe, a six-column image wall and three selected items, followed by the text list, rotating image strip, phone/panel, type cuts and logo. The interface is labelled as a mockup, not a real Sela Tone website. Text and large headline cards replace unverified metrics. The AI-generated images are stills of imagined people; none are actual Sela Tone personnel, customers or branches, and some images repeat. It is an approximation rather than a frame-for-frame reconstruction.

It is silent per user choice, 20 seconds, 1920×1080, 60 fps, H.264. There is no song, beat analysis, sound-effects timing, or loudness normalization. 40 half-second probe frames were reviewed before the last small interface adjustment and 20 one-second frames from the final MP4 were checked. The Playwright renderer takes three subframes per frame and blends them with ffmpeg `tmix`. Composition code and assets are seekable and deterministic.

```
cd selatone_minimal_film
npm ci
CHROME=/path/to/chromium HTML=index-v3.html node render-v2.cjs --probe
CHROME=/path/to/chromium FFMPEG=/path/to/ffmpeg HTML=index-v3.html OUTPUT=../deliverables/selatone_minimal_silent_v3.mp4 node render-v2.cjs
```
