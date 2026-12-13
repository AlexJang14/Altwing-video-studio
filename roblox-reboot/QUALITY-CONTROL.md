# Delivery verification

This is a **Roblox Studio source delivery**, prepared December 13, 2026. No Roblox Studio executable, connected Studio controller or actual Studio video capture was available in the current Linux environment. A completed Roblox MP4 is **not delivered**. The previous completed Remotion movie is preserved and is not substituted for this reboot.

| Actual check | Result and scope |
| --- | --- |
| Luau syntax compilation | PASS — 13 source/test modules compiled with the official Luau 0.750 CLI. This is not Roblox API execution. |
| Portable motion and state checks | PASS — 244,153 assertions over all 1,800 episode frames and 360 proof samples; no failures. Checks include continuous root movement, crew spacing, analytic reach, Motor6D transform equations, authored foot support, control contact and the unresolved ending. |
| Quantitative motion scope | Minimum crew root distance 3.1401 studs; maximum analytic reach error 0; maximum sampled root displacement 0.5931 studs/frame; joint-equation error below 1.84e-14 studs. Root-distance envelopes and analytic poses do not certify every visible mesh intersection in Studio. |
| Place and reusable models | PASS — Rojo 7.7.1 built the place; its 35 instance references resolve, including all 15 R15 Motor6Ds. Both exported model files passed an actual Rojo XML parse/serialize round-trip; five KeyframeSequences are present. The scene contains 1,027 authored primitive parts and 12 signs. Studio opening is unverified. |
| Standalone reproducibility | PASS — copied source/assets into an isolated folder without parent-project files, then executed the build and source checks. The rebuilt place SHA-256 exactly matches the delivered place; no Node.js or voice-model download was needed. See `tests/standalone-rebuild-result.json`. |
| Actual exported FBX re-import | PASS in Blender 4.3.2 only — 60 meshes, largest 17,820 triangles, maximum three bone influences, seven bones, zero weighted Root vertices; all four open-eye components have nonzero geometry. All mesh boundary counts are zero after geometric welding on temporary copies. Roblox importer acceptance remains unverified. |
| Derived asset visual review | Front/rear **Blender** stills inspected: original rounded gray/white penguin, visible eyes, yellow bill/feet and natural flippers; separate compact navy back panels. These images are labeled asset reviews, not Studio proof frames. |
| Audio and captions | PASS for files/waveform presence — real 60-second AAC stereo master fully decodes; all 16 voice cues correlate at their authored offsets (minimum 0.9467). Loudness is -17.91 LUFS, true peak -4.89 dBTP; 40 nonoverlapping caption segments are supplied. Generated voices, stems, script and alignment evidence are included. Results in `tests/audio-result.json` do not establish human listening or synchronization with a captured movie. |
| Preservation | Original organic/Wing GLBs match their recorded hashes. Previous final movie still matches SHA-256 `5aea128f6e97820b56755bf984795d046554f0411af260f47c284a87ef642e90`. Prior releases are untouched. No live AltWing, database, DNS, publishing automation, payment or Episode 2 operation occurred. |

The export work corrected two actual offline conversion defects: runtime-hidden open-eye/brow groups had been flattened at zero scale, and small procedural tubes/bill seams had uncapped ends. The expression transforms were restored before flattening, eye surfaces conformed to the original face, and only the derived meshes were capped. The originals remain unchanged. Old failed inspection records are retained in the working project's evidence directory; they are not recast as passing results.

## Remaining Studio checks — none assumed passed

1. **UNVERIFIED:** FBX and texture import, hierarchy/marker preservation, mesh permissions and Skin/Bone behavior in Roblox Studio.
2. **UNVERIFIED:** actual 12-second proof, natural movement, feet, Wing deployment, front/back appearance, spatial readability, performance and camera clipping. The project blocks the full run until an actual current proof meets its runtime criteria and an operator confirms visual inspection.
3. **UNVERIFIED:** full 60-second Studio playback, shared-cover raycast, lighting, all character/environment intersections, phone safe areas and story comprehension.
4. **UNVERIFIED:** human listening, narration pronunciation, picture/audio/subtitle synchronization and full captured-video inspection.
5. **NOT RENDERED:** new Roblox MP4. The supplied mux utility requires a real capture and cannot manufacture or authenticate Studio footage. It verifies technical output only after receiving that capture.

Exact executable checks and machine-readable results are in `tests/` and `scripts/check-source.py`, `scripts/check-audio.py`, and `scripts/verify-assets.py`. No synthetic account, assumed engine success or fictitious audience metric is used as verification evidence. The missing Instagram reference recording was not reviewed. The inherited rights exception is preserved and is not a new clearance claim.
