# THE LAST WING — Roblox reboot

Episode 1: **The Perfect Wing**. This is the separate Roblox Studio source edition, not the previous Remotion film.

**Delivery status:** the complete 60-second scene is scripted and the place file builds with Rojo. Roblox Studio is not available in the production environment used to prepare this package. Studio import, the 12-second proof, full playback, lighting/performance review, audio listening and an actual Roblox MP4 are **UNVERIFIED**. The package contains no replacement movie falsely labeled as a Roblox render. See [QUALITY-CONTROL.md](QUALITY-CONTROL.md) for the exact checks performed.

## Open the scene — no Node.js or Rojo installation needed

1. On Windows or macOS, install/open Roblox Studio using https://create.roblox.com/docs/studio/setup. Open the supplied `AltWing-The-Perfect-Wing-Roblox.rbxlx` from your extracted folder. This is a local film set; do not publish it over another game or the AltWing website.
2. In Studio's 3D Importer, select `assets/Wangdoo-Scout-Rig.fbx`. Keep `Wangdoo-Albedo.png` in the same folder. Use **Rig Type: Custom**, **Merge Meshes: OFF**, **Keep Zero Influence Bones: ON** and retain the named mesh hierarchy. Do not import as an R15 avatar or enable UGC avatar validation. Wangdoo has seven bones, including an intentionally unweighted Root. The supplied `.glb` is an alternate/archive asset; the controller and these instructions target the FBX hierarchy.
3. Import into the local place, then move the complete imported Model to `ReplicatedStorage > AltWing > Assets`, naming that Model exactly **Wangdoo**. The body, all named face meshes, 23 independent back components and 12 small `Marker…` meshes must stay together. Do not merge or delete the markers. The supplied R15 astronaut is already in the place.
4. Check that the `Body_…` MeshPart has the baked `Wangdoo-Albedo.png` as its TextureID or SurfaceAppearance ColorMap. If the importer did not assign it, assign the supplied image there. The Studio importer may require an authorized account/asset upload and mesh/texture permissions; acceptance by that service has not been tested here. No public asset IDs or credentials are assumed.
5. Use Play, not Run. The local player receives the cinematic GUI. Missing geometry, bones, open eyes or body texture cause a visible preflight message and block playback; there is no dummy penguin fallback. Read Studio Output for the exact failure.

## Run the proof, then the episode

1. Use Studio Device Emulator with a custom **1080 × 1920 portrait** target. The effective recorded viewport may be smaller than that on your monitor; inspect the actual capture dimensions later.
2. Click **Run 12-second Studio proof**. It includes both characters walking, the natural flippers, independent Wing deployment, and a front-to-rear camera move. There is a three-second capture leader before the timeline.
3. Inspect the actual proof: rounded gray/white face, visible open eyes, yellow beak/feet, no mechanical arms; compact navy Wings on the back only; planted R15 feet; readable bright station; no obvious overlap or clipping. Check Output for runtime errors. The runtime records actual joint/boot observations and requires at least 300 observed render frames. These runtime criteria do not replace the visual check.
4. Only if the proof actually looks correct, click **I inspected this proof — run 60s episode**. That click records an owner-reported visual confirmation in the current Studio session, not an independent certification. A failed/interrupted or newly started proof clears the previous confirmation. Escape stops playback.
5. Capture the full episode. It goes from the welcome station to the rescue, Scout reveal, control reach, shared drone cover, wingless captive, magnetic restraint, unselected A/B choices, factory/name slot and gray approach. It cuts to black after **3 → 2**, before any replacement or choice outcome. The original Wing stays attached. The A/B ending requests audience comments; it is not interactive branching inside an MP4.
6. Preserve the `ALTWING_STUDIO_RESULT` JSON printed in Output for each performed run. `UNVERIFIED` results are intentional when the relevant event was not executed. Stop and correct actual Studio failures before calling the episode complete.

## Sound and final export

The Studio set deliberately does not depend on uploaded audio IDs. Playback there is silent; use the included 60-second `assets/audio/edit-master.m4a` during external editing. It contains narration, the calm station role, original score and effects. Lossless stems, individual voice WAVs, the script, short captions and timing evidence are also included. Captions are already drawn by the cinematic HUD; the SRT is an alternative for editing, not a second layer to burn over those captions.

Record the portrait viewport without editor controls, mouse pointer or microphone audio. Record the leader and entire episode, identify the **actual first episode-frame timestamp** in your capture, then use Python 3 and FFmpeg/ffprobe:

```sh
python3 scripts/mux-capture.py --input /path/to/real-studio-capture.mp4 --start 3.200 --output /path/to/the-last-wing-ep01-the-perfect-wing-roblox-final.mp4
```

`3.200` is an example offset, not a measured capture timestamp. Replace it with the actual offset. The utility refuses incomplete footage or an undersized/wrong-aspect viewport by default. `--allow-upscale` explicitly permits a lower-resolution capture to be upscaled; `--allow-crop` explicitly permits a reviewed centered crop of a wider source. Prefer a clean native portrait capture. Neither flag establishes native rendering quality or authentic Studio origin.

The utility produces a 60-second, 1080 × 1920, 30 FPS H.264/AAC file and verifies 1,800 decodable video frames. You must still inspect the entire actual capture and listen for voice clarity, synchronization, continuity, Wing placement, captions and the final cut. It cannot capture Studio or infer which application generated its input. **No such capture was available when this source package was delivered.**

## Editable source and optional rebuild

`src/` contains all Luau controllers. `Motion.luau` owns the 12/60-second timelines, camera, coordinated humanoid pose math and story state. `build-place.py` creates the original block environment and R15 rig. `export-wangdoo.py` converts a derived copy of the preserved organic mesh and separate Wing into the custom rig; source GLBs are included in `assets/source/`. Original source meshes are not edited in place.

The supplied place, FBX, Blend, audio and animation clips are already generated. Rebuilding is optional. Use **Python 3.12, Luau 0.750 and Rojo 7.7.1**; add `luau`, `luau-compile` and `rojo` to PATH or set `LUAU`, `LUAU_COMPILE`, `ROJO` to their executables. Official downloads and the Linux binary checksums used here are in `docs/BUILD-TOOLS.json`.

```sh
python3 scripts/build-place.py
python3 scripts/check-source.py
```

`check-source.py` needs Python's standard library, the pinned build tools, and FFmpeg/ffprobe. Optional `scripts/check-audio.py` additionally needs NumPy and measures actual voice-cue presence in the AAC master; its result is not human listening or picture synchronization.

Run these commands from this folder. No Node/npm, secret, API key or live AltWing backend is required. Building generates the place and original reusable `Astronaut-R15.rbxmx` and `Astronaut-Animation-Clips.rbxmx`. The five standard KeyframeSequences (walk, run, turn, react, reach) can be inserted for inspection in Studio's Animation Editor. The actual film controller drives its own R15 NPC Motor6Ds in PreSimulation; it does not change player-avatar joint settings or require published animation IDs. Root motion is authored separately in `generated/animation-samples.json`. Clip import/playback remains unverified in Studio.

For asset regeneration, use **Blender 4.3.2**:

```sh
blender -b --python scripts/export-wangdoo.py
blender -b --python scripts/verify-assets.py
blender -b --python scripts/review-exported-asset.py
python3 scripts/build-place.py
```

For optional voice regeneration, install the versions in `docs/VOICE-RUNTIME.json`, plus `vosk==0.3.45`, and set `KOKORO_MODEL`, `KOKORO_VOICES`, and `VOSK_MODEL` to the official downloaded model files/directories documented there. Then run `scripts/make-audio.py`. Models are not bundled or needed for capture/muxing. Expected-grammar-assisted word timing includes explicitly identified interpolated words; it is not an independent transcript validation. Rebuild the place after changing captions. Local builds are not automatic evidence that Studio imported or rendered successfully.

No Episode 2, live-site deployment, production database change, catalog character, reference-creator asset or paid service is included. Previous episode releases are preserved. AltWing's real purpose is engineering-interest exploration; fictional Wings are not claims about website features.
