# Episode 1: THE SIGNAL

This complete 70-second film supersedes the Moon story only for this new edit.
All earlier source, films, releases and rights evidence remain preserved.

Preferred character: native commit `5ba43e446bac94e503bf54b9830c8c03a8f32e23`,
used unchanged in the AltWing brand edit `6b3f63b1aacbdd148a300237492b0530f95be4a0`.
The original `public/call/wangdoo-coherent.glb` is retained. The derived
`public/signal/wangdoo-preferred-organic-locked.glb` removes only scene links to
old mechanical covers, exposing the existing fused organic flippers. Its binary
vertex buffer, mesh/material definitions, controller transforms and original
facial/flipper animation implementation are preserved. See the model lock JSON.

The new machine is `public/signal/wangdoo-back-wings.glb` and its editable Blender
source. It has two standalone rigid-joint deployment clips and an independent
`WangdooBackWingRoot` attached to `WangBody`, never to the natural flippers.
Runtime pose/easing is deterministic in `src/signal/motion.ts`. Greeting, manual
release, cover, short propulsion bypass, twin reveal and matching core pulses
share one continuous interior coordinate system. A/B is an audience comment
choice; MP4 files do not have clickable buttons.

## Reproduce

Use Node 22+, the locked npm dependencies, Chromium/Google Chrome, full FFmpeg
with ffprobe, Python 3 and Pillow 11.3.0. `npm ci --no-audit --no-fund`;
`npm run typecheck`; `npx tsx scripts/signal/checks.ts`.
Open the actual editable timeline with `npx remotion studio src/signal/index.tsx`.
Historical-commit assertions in the checks require a full Git clone of the linked
video-studio repository. The source ZIP contains all baked rendering inputs and
can render/edit without downloading Git history or regenerating speech.

`CHROME_PATH=/path/to/chrome node scripts/signal/render.mjs characters` renders
actual before/after model views. `... render.mjs qa` renders story samples.
`... render.mjs preview N` renders each of 14 five-second sections, N=0..13.
Copy those files to `work/signal/segments-preview/`, then run
`python3 scripts/signal/assemble.py preview` and
`python3 scripts/signal/contact-sheet.py preview`. Inspect the encoded full
preview and action samples before recording `docs/signal/PREVIEW-REVIEW.json`.

`... render.mjs final N` renders 28 native 75-frame sections, N=0..27. Assemble
from `work/signal/segments-final/` with `assemble.py final`. This validates every
video frame and joins one uninterrupted, already supplied 70-second audio master.
The Signal GitHub Actions workflow executes this same process in parallel. Native
sections use high-quality H.264 CRF 12 intermediates; independent decoders feed
one continuous CRF 18 final encode. This normalizes section timestamps and codec
state, preserves all 2100 native frames, and avoids platform-incompatible CRF 0.
Preview correction reuse checks every pose/camera frame and preserves completed
seed frames before replacing changed sections; the final render reuses no clips.

Serve deliverables with `python3 -m http.server 8097 --directory
work/signal/deliverables --bind 127.0.0.1`, then run `playback.mjs` and
`continuous-playback.mjs` for actual Chromium MP4 seek/play-through tests.

The shipped voice clips, timing JSON, captions, SRT, complete master and lossless
stems are ready to edit without regenerating speech. Optional speech regeneration
uses kokoro-onnx 0.6.1, onnxruntime 1.32, NumPy, the Apache-2.0 Kokoro-v1.0 model
and voices-v1.0.bin, locally placed under `work/reset/voice/`; the stock voice is
`am_michael`. Build the separate mechanical asset with Blender 4.3.2 and NumPy via
`blender -b --python scripts/signal/build-back-wings.py`. Run
`restore-preferred.py` only when restoring the original asset from the identified
commit; it asserts exact byte identity before writing a derived file.

Finite poses, contact markers and sampled image inspection do not prove absence
of all possible arbitrary mesh intersections. Decoded audio metering and playback
are distinguished from human listening. No live AltWing, private data, purchased
services, cloned voice or additional episode is part of this work.
