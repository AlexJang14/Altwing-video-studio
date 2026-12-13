# The Last Wing — Episode 1: The Perfect Wing

This separate revision preserves the completed Wrong Wing correction at `a16c8f8c36746085d132ce60e0464ef7e33110a1` and its public release. It is a new 65-second narrator-driven mystery, with a welcoming station, matching gray visitors, a rescue message, Scout discovery, coordinated drone escape, a wingless captive, a back-only magnetic restraint, an unresolved audience vote, a standardization factory, Wangdoo's reserved empty slot, and a countdown cut before two becomes zero.

The organic Wangdoo GLB, natural flippers, facial implementation, original astronaut GLB and baseline rig are byte-locked in BASELINE.json. Only the independent back Wing is newly built: three overlapping rounded panels per side, compact concealed hinges, thin cyan channels and an amber propulsion core. No rods or robotic natural arms. The astronaut operates a reachable hidden button and a nearby wall console; he does not grapple with Wangdoo.

## Open the editable project

Use Node 22+, Chromium or Chrome, and ffmpeg/ffprobe. From the project directory:

```sh
npm ci --no-audit --no-fund
npm run typecheck
npx tsx scripts/perfect-wing/checks.ts
npx tsx scripts/perfect-wing/clearance.ts
npm run perfect:studio
```

The active composition is `The-Perfect-Wing-Episode1`, 1950 frames, 1080 × 1920, 30 FPS. The six-view asset inspection is `Perfect-Wing-Character-Inspection`. The render/assemble/media/playback scripts are under `scripts/perfect-wing`; the workflow is `.github/workflows/perfect-wing-render.yml`. A final render requires an actual complete preview review and matching frozen input hashes. The full audio master is remuxed continuously during assembly; section audio is not concatenated.

The supplied GitHub Actions workflow reproduces the render on Ubuntu 24.04 with Node 22, Chrome and `/usr/bin/ffmpeg`/`ffprobe`. It renders every native frame in 26 independently verified sections, assembles one continuous stream and audio master, then performs complete decoding, actual browser playback, geometry checks and source-voice timing correlation. The committed PREVIEW-REVIEW.json records the actual complete preview and exact frozen render-input hashes. `render.mjs final <chunk>` requires those hashes to match; it never silently substitutes a different asset.

The source includes generated voice WAVs, score/foley stems, the AAC master, script, short caption JSON/SRT and timing evidence. Rendering needs no voice or recognition model download. Voice regeneration uses the existing licensed Kokoro model and `kokoro-onnx` runtime described in `docs/wrong-wing/VOICE-RUNTIME.json`. Caption timing regeneration additionally uses `vosk==0.3.45` and the official `vosk-model-small-en-us-0.15` model from https://alphacephei.com/vosk/models. The alignment script uses expected-cue grammar and records actual word times; it is not independent transcript validation. The unknown proper name is matched through explicit phonetic tokens and displayed as Wangdoo.

## Scope and references

The written production brief was available. No Instagram screen recording was present in the current attachment set or workspace, so no claim is made to have inspected or matched its precise pacing. The earlier completed episode and supplied character direction were available. All environments, station branding, module geometry, motion, score and foley in this revision are project-created with AI coding assistance. No Instagram UI, protected game asset, stock music or reference-video footage is copied.

Actual encoded-film visual inspection is separate from compiler checks, physical tests and full browser playback. Sampled bounds/frames do not certify every possible continuous intersection or subjective audience appeal. No human audio listening is claimed. The old mascot/reference-image rights limitations and previously accepted exception remain explicit; this revision grants no new underlying third-party permission. Existing software/font notices are preserved, and no new open-source license is applied to AltWing's proprietary work. See the inherited `docs/wrong-wing/LICENSES.md` and the added CREDITS.md.

No live AltWing deployment, database write, paid service or Episode 2 animation is part of this revision.
