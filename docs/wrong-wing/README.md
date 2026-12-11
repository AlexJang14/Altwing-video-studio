# The Wrong Wing — editable production

Separate branch `codex/ep01-the-wrong-wing`; previous Director’s Cut and all earlier source remain preserved. `PRODUCTION-BRIEF.txt` is the supplied creative direction. The film is 71 seconds, 2130 frames, 1080 × 1920 at 30 FPS, H.264 with stereo AAC. The separate authentic-product promo is 15 seconds.

Reproduce with Node 22 or newer, `npm ci`, `npm run typecheck`, and `npx tsx scripts/wrong-wing/checks.ts`. Use `node scripts/wrong-wing/render.mjs characters` for six actual model/contact views and `node scripts/wrong-wing/render.mjs qa` for actual scene stills. Full rendering is in `.github/workflows/wrong-wing-render.yml`: 15 preview sections or 29 native final sections, followed by independent section decoding, continuous assembly, contact sheets, actual browser playback and media/audio measurements. `docs/wrong-wing/PREVIEW-REVIEW.json` gates native rendering after actual full-preview inspection.

Open the correct editable episode with `npx remotion studio src/wrongWing/index.tsx`. The legacy `npm start` entry remains preserved for earlier work. The focused additional checks are `npx tsx scripts/wrong-wing/replacement-clearance.ts` and `npx tsx scripts/wrong-wing/crew-clearance.ts`.

The automated render environment is Ubuntu 24.04. Local scripted rendering needs ffmpeg, ffprobe and Chromium; `CHROME_PATH` overrides the default `/usr/bin/chromium`. Blender is needed only to regenerate the independent mechanical asset. The workflow provides the complete parallel rendering and assembly sequence.

The GLB/Blend models, sound masters, captions, stock-voice timing, procedural model builders and product-capture evidence are under `public/wrong-wing` and `scripts/wrong-wing`. Blender 4.3 or compatible recreates the independent standardized replacement module. The original organic body, natural flippers, face implementation, rig and matte-black astronaut asset are byte-locked to commit `90c8db6e97666307ac3c66b892e4dda556bf1494`. The new mechanical safety harness and receiver are separate back-mounted objects.

Audio regeneration uses Python, numpy, Kokoro-ONNX, onnxruntime and ffmpeg with the project’s Kokoro v1 weights/stock voices. Existing weight paths are in the scripts; official download instructions, exact runtime versions and model hashes are recorded in `VOICE-RUNTIME.json`. All generated voice files and audio masters are included, so TTS weights and Python are unnecessary for normal film rendering. No paid service or cloned voice.

The three `public/wrong-wing/promo-*.mp4` inputs included in the editable source are native-resolution excerpts from the inspected final episode, not enlarged preview clips. Their extraction ranges and SHA-256 hashes are recorded in `FINAL-REVIEW.json`. They let the independent promo composition run immediately without first rendering the episode.

The product footage shows the actual public AltWing UI. Its GET-only TLS-verified capture mirror and fresh capture record document anonymous DNT/GPC/opt-out execution, blocked APIs/telemetry and zero production writes. Fictional powers are not represented as website features.

The A/B ending is an audience comment invitation in an MP4, not a clickable player. Model/contact sampling does not certify every triangle collision; actual encoded-frame inspection, full decoding and browser playback are recorded separately. Human listening is not claimed. Episode 2 has a continuity document only.
