# WING CITY — completed Episode 1 verification

The final film is **65.000 seconds, native 1080 × 1920, 30 FPS, 1,950 frames**, H.264/yuv420p with stereo 48 kHz AAC. Its SHA-256 is `ff3316a51563ec80b0f5ee5d103ef5846ab1c2759a1d5d7b2326a24f252be8eb`.

Rendered source: `4259415c36f97e1d23b0254ba7fde1d317cafc50`. All 29 jobs passed in [the actual native render](https://github.com/AlexJang14/Altwing-video-studio/actions/runs/49191029036). Rendering uses Remotion and Three.js; the current revision contains no Roblox project.

| Check | Actual result |
| --- | --- |
| Complete H.264 decode | PASS — all 1,950 frames |
| Actual continuous Chromium playback | PASS — reached 65 seconds, 1,950 frames, zero dropped frames, no media/page errors |
| Source narration placement in final AAC | PASS — all 13 cues matched, maximum offset 0.0 seconds |
| Audio measurements | −17.15 LUFS; −1.79 dBTP |
| Character/attachment/reach checks | PASS — 1,950 frame checks; back-Wing mount error 0; no unreachable targets or recorded unsupported foot samples |
| Sampled mesh clearances | PASS — actual transformed mesh bounds at tested positions; not exhaustive collision certification |
| Final encoded ending | PASS — 64.9-second sample is RGB 0; audio peak after the cut is 0 |
| Protected original character/source files | PASS — all six baseline hashes match; original completed Perfect Wing movie unchanged |
| Preview-to-final freeze | PASS — all 275 frozen runtime input hashes match |

The full corrected low-resolution preview was rendered and inspected before the native final. Two concrete framing issues were corrected: storefront occlusion at arrival and the hidden switch near the edge of the scan shot. The introduction label also received a dark readable backdrop. Unchanged preview frames were retained; the native final then rendered all 1,950 frames at full resolution.

Visual review used the complete 50-panel final contact sheet and supported distributed video-frame inspection across the episode, with denser preview windows for Scout, pursuit, restraint and ending. Native-final drone and factory clips were inspected through actual distributed frames. This is sampled visual review, not a claim that a human watched every frame. Complete technical playback is independently recorded in `playback-final.json`.

Wangdoo's organic face, belly, natural flippers and proportions remain unchanged. The separate mechanical Wing stays on his back. Scout reveals a real switch and the astronaut acts on it. The factory reveals captured individual Wings and standardized gray replacements. The empty slot and final station message identify Wangdoo as the intended arrival. No choice is selected and no Wing is detached or replaced. The A/B ending invites an audience comment vote; an MP4 does not provide clickable branching.

The film carries the authentic AltWing invitation: **EVERYONE HAS THEIR OWN WINGS. FIND YOUR OWN WING — ALTWING.ORG.** Wing City and Wing powers are fiction, not claims of gameplay on the educational website. No live AltWing website, database, DNS, administrator access or publishing automation was modified.

Limitations: the referenced Instagram recording was not supplied as an accessible file, so its footage was not reviewed. Audio was technically verified; this environment did not support subjective listening, and no human listening or pronunciation certification is claimed. The existing reference-image rights uncertainty and accepted release-policy exception remain documented; continuity hashes do not prove exclusive copyright. No paid service, new Roblox project or Episode 2 was used.

The editable source archive preserves the earlier project, locked dependencies, committed audio/stems, captions, timeline, original assets, reproduction instructions and this verification record. See `quality-control-report.json` and `MANIFEST.json` for file hashes and detailed evidence.
