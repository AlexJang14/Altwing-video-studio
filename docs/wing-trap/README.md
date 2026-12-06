# Episode 1: THE WING TRAP + 15-second AltWing Reel

This edit uses the existing `src/signal/` project on the separate
`codex/ep01-the-wing-trap` branch. The completed Signal film and source remain
preserved at `a0c15f8628251626d8359cceb26a08dba0fe3782` and its public release.
No AltWing production code, backend, accounts or data are changed.

The preferred organic body, face, flippers and original facial implementation
remain byte-locked. The exact existing back-Wing GLB is reused. `SignalBaseline.ts`
preserves the existing deployment, scan, manual gate release, cover and propulsion
performance. `motion.ts` retimes those shots and adds the trap. `Retrieval.tsx`
contains the separate physical retrieval assembly and instanced collection props.
The captive variant hides only the mechanical Wing shoulder trees and displays
vacant connectors; no anatomy is replaced. Detaching/pulling affects the new
back assembly only. The final film leaves the audience choice unresolved.

## Edit and reproduce

Node 22+, the locked npm dependencies, Chromium/Chrome, full FFmpeg/ffprobe,
Python 3 and Pillow 11.3.0 are required. Run `npm ci --no-audit --no-fund`,
`npm run typecheck`, and `npx tsx scripts/wing-trap/checks.ts`.
Open `npx remotion studio src/signal/index.tsx`.
Compositions are `The-Wing-Trap-Episode1` (62 s, 1860 frames) and
`AltWing-Find-Your-Wing-Promo` (15 s, 450 frames), both 1080 × 1920/30 FPS.

`CHROME_PATH=/path/to/chrome node scripts/wing-trap/render.mjs qa` makes actual
shot samples. Render `preview N`, N=0..12, then place the resulting sections in
`work/wing-trap/segments-preview/` and run `assemble.py preview` followed by
`contact-sheet.py preview`. Inspect the encoded whole film before creating
`docs/wing-trap/PREVIEW-REVIEW.json`. Render `final N`, N=0..24, to produce every
frame at native resolution; assemble from `segments-final/` with the same scripts.
Native sections use CRF 12 intermediates and one continuous CRF 18 final encode.
Temporary renderer bundles symlink the existing public assets, rather than copying
all historical episode assets. The exported MP4s and source ZIP are self-contained.

Run `render.mjs promo` for the native 15-second product Reel. Its character clips
are genuine reused frames from the completed Signal movie; product clips are
actual public AltWing UI footage. All baked sound, stock voice clips, captions,
complete masters and lossless stems are supplied. Speech regeneration is optional:
Kokoro-onnx 0.6.1, onnxruntime 1.32.0, the existing Apache-2.0 Kokoro model and
voices under `work/reset/voice/`, and the stock `am_michael` voice are used by
`voice.py` / `promo-voice.py`; `sound.py` / `promo-sound.py` build the mixes.

`media-check.py` probes and decodes both complete files and meters their actual
AAC tracks. Serve deliverables on loopback port 8150 and run `playback.mjs` for
continuous real Chromium playback and seek checks. Visual inspection, finite
geometry tests, technical audio analysis and unperformed human listening are
reported separately; compilation alone is not cinematic approval.

## Authentic product capture

`public/wing-trap/product/capture-provenance.json` records source URLs, actual
browser/version, public asset hashes, request restrictions, real input/estimate
changes and no permitted production API writes. A direct Chromium TLS attempt
failed its trust check. The capture therefore uses `capture-mirror.py`, a
loopback-only, TLS-verifying, GET-only mirror of unmodified public HTML/assets.
`capture-product.mjs`, `capture-action.mjs` and `capture-lab.mjs` run fresh
anonymous contexts with analytics consent off, DNT/GPC and external/API requests
blocked. No credentials, real feedback submission or administrator page is used.
Only first-scenario preview selection and local sensor-confidence sliders move.
The genuine lab is labeled separately from the fictional Scout Wing power.

A/B is an audience comment invitation, not a clickable MP4 interface. The real
site explores engineering interests and educational challenges; it does not equip
fictional powers. No extra episode, paid service or live-site deployment is used.
