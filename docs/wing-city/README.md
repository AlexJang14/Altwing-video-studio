# THE LAST WING — Episode 1: WING CITY

This revision returns to the original **Remotion / Three.js** production pipeline. The complete episode is **65 seconds, 1,950 frames, 1080 × 1920 at 30 FPS**. The direct request's 55–65-second limit takes precedence over the attachment's longer 85–95-second outline. The longer outline is condensed into a city/rule, rescue message, Scout discovery, pursuit, wingless captive, back-only restraint, standardization factory and unresolved audience choice. No Roblox tooling, imported Roblox project or manual gameplay capture is required.

The storytelling baseline is completed Perfect Wing source `3cd235a99fab409f3ef02696954bd0e8d838dc21`. That film/release and the separate canceled Roblox experiment remain preserved. Wangdoo's organic GLB, face implementation, natural flippers, proportions and independent back-Wing GLB are hash-locked in `BASELINE.json`. The black explorer retains the original rig, with simpler reactions and smoothed heading changes that counter-rotate foot targets to preserve their world-space placement.

## Edit and reproduce

Use Node 22+, Chrome/Chromium, system FFmpeg/ffprobe, Python 3.12 and Pillow/NumPy. Dependency versions are locked in the root package-lock. From the complete source repository:

```sh
npm ci --no-audit --no-fund
npm run typecheck
npx tsx scripts/wing-city/checks.ts
npx tsx scripts/wing-city/clearance.ts
npx remotion studio src/wingCity/index.tsx
```

Composition: `The-Wing-City-Episode1`. Reusable asset inspection: `Wing-City-Character-Inspection`. All animation is deterministic from the current frame. No live AltWing API, student data or account is needed to render.

The workflow `.github/workflows/wing-city-render.yml` produces a complete half-resolution preview in 13 sections, or a native-resolution final in 26 sections. It reassembles independently decoded sections into one continuous H.264 stream with a single continuous AAC audio master. It verifies all 1,950 decoded frames, source-WAV placement, browser playback, character mounting/reach/foot support and sampled trap/replacement clearances. `render.mjs final` additionally requires the actually reviewed complete preview and matching frozen input hashes in `PREVIEW-REVIEW.json`.

Generated narration, score/effects stems and caption timing are committed in `public/wing-city/`; rendering does not require speech or recognition models. Optional regeneration uses the inherited licensed Kokoro weights/stock voices and Vosk setup documented in `docs/wrong-wing/VOICE-RUNTIME.json` and the original Perfect Wing instructions. Run `scripts/wing-city/voice.py`, `align-captions.py` and `sound.py` in that order with the existing local speech environment. Alignment uses actual WAVs and an expected-word grammar; unmatched words are explicitly documented as interpolated, not independently verified transcription.

## Story and verification scope

The bright district uses original colorful block architecture, original geometric visitors, warm pathways and a stylized planet. The industrial district uses cobalt surfaces, visible shared cover and a clear bypass. A physical Scout emitter reveals the maintenance switch before the astronaut presses it. The factory processes a different collected Wing; Wangdoo's original Wing remains attached in every frame. The magnetic structure holds the back mechanism, leaving his natural flippers free. Both emergency choices remain unselected. The countdown stops at two, then black, with no post-ending advertisement.

The real invitation is **FIND YOUR OWN WING — ALTWING.ORG**, an educational engineering-interest exploration platform. Wing City and its powers are fictional; the film does not imply that they are website gameplay features. The A/B ending requests comments and is not clickable MP4 branching.

Only the written reference brief was available in the new attachment; a referenced Instagram recording was not present in the attachment directory. No claim of inspecting its exact footage, voice or pacing is made. Actual results, encoded-film samples, complete playback evidence and remaining limitations are recorded in the final QA report. Sampled geometric/visual checks are not an exhaustive proof against every possible continuous mesh intersection or a test of audience appeal. Human listening is not claimed without actual listening evidence.

No live AltWing website, DNS, backend, historical data or publishing automation change is part of this video task. No paid generation service or Episode 2 is introduced.
