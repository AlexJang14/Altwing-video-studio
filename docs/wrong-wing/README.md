# The Wrong Wing — editable production

Separate branch `codex/ep01-the-wrong-wing`; previous Director’s Cut and all earlier source remain preserved. `PRODUCTION-BRIEF.txt` is the supplied creative direction. The film is 71 seconds, 2130 frames, 1080 × 1920 at 30 FPS, H.264 with stereo AAC. The separate authentic-product promo is 15 seconds.

Reproduce with Node 22 or newer, `npm ci`, `npm run typecheck`, and `npx tsx scripts/wrong-wing/checks.ts`. Use `node scripts/wrong-wing/render.mjs characters` for six actual model/contact views and `node scripts/wrong-wing/render.mjs qa` for actual scene stills. Full rendering is in `.github/workflows/wrong-wing-render.yml`: 15 preview sections or 29 native final sections, followed by independent section decoding, continuous assembly, contact sheets, actual browser playback and media/audio measurements. `docs/wrong-wing/PREVIEW-REVIEW.json` gates native rendering after actual full-preview inspection.

The GLB/Blend models, sound masters, captions, stock-voice timing, procedural model builders and product-capture evidence are under `public/wrong-wing` and `scripts/wrong-wing`. Blender 4.3 or compatible recreates the independent standardized replacement module. The original organic body, natural flippers, face implementation, rig and matte-black astronaut asset are byte-locked to commit `90c8db6e97666307ac3c66b892e4dda556bf1494`. The new mechanical safety harness and receiver are separate back-mounted objects.

Audio regeneration uses Python, numpy, Kokoro-ONNX, onnxruntime and ffmpeg with the project’s documented Kokoro v1 weights/stock voices. Existing weight paths are in the scripts; weights can be downloaded from the official Kokoro model repository under its Apache-2.0 terms. No paid service or cloned voice. Exact runtime/model versions and license notices remain in the existing studio.

The product footage shows the actual public AltWing UI. Its GET-only TLS-verified capture mirror and fresh capture record document anonymous DNT/GPC/opt-out execution, blocked APIs/telemetry and zero production writes. Fictional powers are not represented as website features.

The A/B ending is an audience comment invitation in an MP4, not a clickable player. Model/contact sampling does not certify every triangle collision; actual encoded-frame inspection, full decoding and browser playback are recorded separately. Human listening is not claimed. Episode 2 has a continuity document only.
