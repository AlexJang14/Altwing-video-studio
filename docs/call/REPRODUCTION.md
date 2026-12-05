# Reproduce Who Called Wangdoo

Use Node.js 22 or 24 and a current Chrome/Chromium. Run `npm ci --no-audit --no-fund`, `npm run typecheck`, `npx tsx scripts/call/check-face.ts`, `npx tsx scripts/call/check-motion.ts`, and `npx tsx scripts/call/check-contacts.ts`. `npm start` opens the original Remotion project; choose `Who-Called-Wangdoo-Episode1` or `Wangdoo-Coherent-Model-Views`.

The repository includes the ready-to-use GLB, editable Blender file, voice WAVs, mixed audio, captions and original soundtrack stems. Rendering does not require downloading a voice model. To rebuild the character, use Blender 4.3.2 with `blender -b --python scripts/call/build_character.py`. Animation is deterministic TypeScript with exported control nodes and smooth per-vertex deformation, not a claimed Blender armature.

`CHROME_PATH=/path/to/chrome node scripts/call/render.mjs characters` renders eight model views. `node scripts/call/render.mjs qa` renders selected episode frames. Render the complete preview with `node scripts/call/render.mjs preview N` for N=0..7; final with `node scripts/call/render.mjs final N` for N=0..15 after documented actual preview inspection. Move each mode's segments into `work/call/segments-preview` or `segments-final` and run `python3 scripts/call/assemble.py preview` or `final`. FFmpeg/ffprobe and Pillow 11.3.0 are required for assembly/contact sheets; GitHub Actions installs pinned tools. Final native delivery comprises exactly 2100 rendered frames, not enlarged preview frames.

For regeneration of stock narration only, install the Apache-2.0 Kokoro ONNX model/voice pack and MIT kokoro-onnx runtime, with CPU onnxruntime, NumPy and required phonemizer. Set KOKORO_MODEL/KOKORO_VOICES or use the documented original paths in `scripts/call/voice.py`. The current deliverables contain all final spoken audio; no third-party voice clone is used. Original sound synthesis is `python3 scripts/call/sound.py` after motion tests create footsteps.json.

Prior film compositions and source folders remain intact. No production AltWing application or database is contacted by the film renderer. The separate product promo reuses the documented November 25 real website capture; it does not represent fictional Wings as playable website powers.


Export clarification: the actual GLB has runtime-deformed organic skin and articulated Scout vanes. The shoulder mantle remains body-mounted; authoring-only shoulder deformation annotations are not present as glTF extras. Use the supplied TypeScript runtime with the exported controls. No conventional Blender armature is claimed.

`model-contract.json` includes legacy nominal `upperDome` descriptive values. The authoritative sculpt is `sample()` in `scripts/call/build_character.py`: dome join at 0.670m, vertical radius 0.290m, horizontal radius 0.350m and depth radius 0.300m, all multiplied by scale 0.94. These descriptive legacy estimates do not drive the rendered geometry.
