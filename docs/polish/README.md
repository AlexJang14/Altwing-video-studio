# The Wing Trap — director’s cut

This branch preserves the completed 62-second Wing Trap release as its baseline. It changes the independent mechanical kit, exploration suit detailing, physical action/camera execution, archive scale, learning cues and matching Reel character clips. The plot and original plush body/face/flipper sources remain unchanged. Only Episode 1 is produced. No AltWing production website, database, account or analytics settings are modified.

Reproduce with Node 22+, `npm ci`, Chromium (or set CHROME_PATH), system FFmpeg/ffprobe, Python 3 plus NumPy/Pillow. Blender 4.3+ rebuilds the two new GLB/Blend models with `blender -b --python scripts/polish/build-back-wings.py` and `blender -b --python scripts/polish/refine-astronaut.py`. Baked narration and audio stems are included; voice regeneration additionally needs Kokoro-ONNX and the existing licensed model/stock voice described in sound-provenance.json. No paid service or API key is required.

Run `npm run typecheck` and `npx tsx scripts/polish/checks.ts`. Render actual comparisons with `node scripts/polish/render.mjs characters`; selected episode frames with `node scripts/polish/render.mjs qa`. Preview sections use `node scripts/polish/render.mjs preview N` (N 0–12), final native sections use `final N` (N 0–24). Put sections in work/polish/segments-MODE, run assemble.py MODE, contact-sheet.py MODE, refresh-promo.py MODE, then render.mjs promo, promo-contact.py, media-check.py MODE and playback.mjs MODE. The playback check expects a localhost file server at port 8150 serving work/polish/deliverables. A full-preview review and asset hashes are required before final rendering.

The Actions workflow polish-render.yml automates the complete renders and technical checks. The standalone Reel reuses authentic Find My Wing and Lost Sensor Lab interactions recorded earlier with production writes/API/analytics blocked. Its updated character clip is extracted from this exact director’s-cut film; it is not an old character render scaled up.

The final MP4 has an audience comment choice, A DETACH or B BOOST. An MP4 cannot contain clickable branching; no unrelated web player is introduced. The ending remains unresolved.

Known scope of verification: finite rig/contact checks and sampled encoded-frame review do not constitute an exhaustive physical collision proof. Automated real Chromium playback does not substitute for human listening, Safari or mobile-device playback. Final evidence identifies what was actually rendered and checked.
