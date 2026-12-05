# Episode 1 — AltWing brand integration

This is a targeted 2D edit of the completed **Who Called Wangdoo?** episode. It does not replace its story, model, animation, sound master or source project. No 3D frames were rerendered. No Episode 2 or website changes are included.

## Changes

- 0–3.5s: a readable official AltWing header wordmark and “AN ALTWING ORIGINAL,” while the opening distress call continues.
- 14–16.7s: “WANGDOO / YOUR ALTWING GUIDE.” The lower-third avoids the close head-tap framing and stays above the original subtitles.
- Scout Wing deployment and identification remain as rendered.
- 61–66s: larger A/B options and comment instruction, with a separate upper brand invitation: “WANGDOO HAS HIS WINGS. WHAT COULD YOURS BE? FIND MY WING — ALTWING.ORG.” Important text stays above the bottom 300px; the CTA avoids the right-side social rail.
- 66–70s: the familiar matching gesture, reaction and black cut retain their original footage and audio. No advertisement follows the cliffhanger.
- Separate 20s **Meet Wangdoo — Discover Your Wing** Reel: existing front/Scout footage, real homepage, real Find My Wing introduction/first scenario, responsive Lost Sensor slider interaction, official wordmark and a readable URL. Short lines use the same licensed stock narrator. Its restrained music bed is original procedural synthesis.

## Authentic product capture

The direct public browser attempt failed with Chromium's certificate-trust error, while ordinary TLS-verified HTTP requests succeeded. A loopback-only, GET-only capture mirror served the **unchanged, actually published HTML and assets** from altwing.org. TLS verification remained enabled. This is locally served production footage, not a new deployment or a substitute mockup. Public asset paths, response hashes, source-review revision, interactions and browser version are recorded in `capture-provenance.json`.

Fresh disposable browser storage, DNT, GPC and analytics opt-out were used. External requests, all APIs and non-GET methods were blocked. No private pages, student records, result generation, feedback submissions or production writes were used. WingMatch was only opened and launched to its first scenario. The Lost Sensor estimate responds to real confidence-slider changes; its learning-model disclaimer remains in the actual application and the promotional edit identifies the activity as an educational simulation. Fictional Wings are not presented as website abilities.

## Rebuild the delivered edits

The small editable handoff contains this revision's scripts, graphics, captured product clips, narration, audio mix, font notices and the exact encoded base film. The complete earlier 3D source remains in the [preserved native-film release](https://github.com/AlexJang14/Altwing-video-studio/releases/tag/who-called-wangdoo-5ba43e44).

Requirements: Python 3.11+, Pillow, NumPy, FFmpeg 7.x with libx264 and FFprobe. Install Python dependencies in a virtual environment, then:

```sh
python -m pip install pillow numpy
python scripts/brand/render.py all
python scripts/brand/verify.py
```

Outputs are placed in `work/brand/deliverables`. The base MP4 must be at `input/the-last-wing-ep01-who-called-wangdoo-final.mp4`; the script verifies its SHA256 before editing. Existing project checkouts can use the preserved native-delivery directory instead, or set `ALTWING_BASE_FILM` to the file.

Optional fresh capture requires Node, the repository's pinned `playwright-core`, installed Chromium and a read-only clone of `AlexJang14/altwing-production` at `work/brand/production-source`. Start `python scripts/brand/capture-mirror.py`, then `node scripts/brand/capture-product.mjs`. Capture traffic remains read-only. Do not point these tools at administrator pages.

For the technical browser check, serve `work/brand/deliverables` on loopback port 8124 and run `node scripts/brand/playback.mjs`. This is a test harness, not an additional player product.

Optional narration regeneration uses `scripts/brand/voice.py`, kokoro-onnx and onnxruntime, with the existing Kokoro model files at `work/reset/voice`. Provided WAVs are sufficient for rebuilding without voice-model downloads. Voice: stock `am_michael`, Apache-2.0 model / MIT runtime, no cloned identity. Existing font notices are preserved. The official logo/mascot uses the previously recorded project permission and release-policy exception; this edit does not establish any new third-party rights or exclusive copyright.

## Verification scope

`brand-verification.json` records actual encoded dimensions, frames, full decoding, audio metering, identical main-episode decoded audio, final-greeting image similarity, capture safety and measured text bounds. Contact sheets and phone images come from actual exported MP4s. `browser-playback-verification.json` records complete headless-browser playback and actual phone-sized screenshots. The marketing review distinguishes sampled visual inspection from a human audio audition and from any unmeasured audience-conversion outcome. No student counts, testimonial evidence or conversion results are invented.
