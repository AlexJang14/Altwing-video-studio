# THE LAST WING — The Moon Opened

This branch creates one new 74-second Episode 1. Previous episodes, source
branches and releases are preserved. No AltWing website, database, analytics,
administrator setting or content-update workflow is changed.

## Reproduce

Use Node 22+, `npm ci`, FFmpeg/ffprobe, and Chrome or Chromium. Dependencies
are locked in `package-lock.json`. Set `CHROME_PATH` to the browser executable
when it is not `/usr/bin/chromium`. Run `npm run typecheck` and
`npx tsx scripts/moon/checks.ts`.

The committed GLB, Blender project, textures, voice WAVs, subtitles, audio master
and stems are sufficient to render without a paid service or generation API.
Open `public/moon/wangdoo-moon-hero.blend` in Blender 4.3+ to edit the new model.
`scripts/moon/build_wangdoo.py` regenerates it. It contains a conventional
weighted armature and embedded Scout/Boost deployment clips. Runtime facial
expression, flight, gripper, tether, camera and spacecraft actions remain editable
in `src/moon/`.

`node scripts/moon/render.mjs characters` renders the neutral inspection views.
`node scripts/moon/render.mjs qa` renders story frames. Preview chunks are
`node scripts/moon/render.mjs preview N` for N=0..7; final chunks are
`node scripts/moon/render.mjs final N` for N=0..29 (75 frames per job). Final rendering checks the
actual full-preview review record. Copy chunks into `work/moon/segments-preview`
or `segments-final`, run `python3 scripts/moon/assemble.py preview` or `final`,
then `python3 scripts/moon/contact-sheet.py MODE` (Pillow required). The dedicated
Moon GitHub Actions workflow performs these steps in parallel. An unchanged
source checkout can also use Remotion Studio and the `The-Moon-Opened-Episode1`
composition directly.

The complete cockpit, ship, moving lunar crust, containment chamber, barrier and
partial appendage are procedural editable 3D assets in `Ship.tsx`/`World.tsx`;
NASA color/height/normal maps and original panel textures are included. Only
Scout or Boost is active at a time. Deployment rotates real weighted panel bones,
not opacity. Flight uses smooth curves and parallel-transported orientation;
the actual exported gripper marker meets the connector neck. These focused
checks do not certify every possible mesh collision or physical simulation.

## Reference and rights limits

The four-view illustration is visible earlier in the conversation, but the
latest WebP/video attachments named in the brief were not supplied as accessible
binary files. No purported reference copy or literal comparison is invented.
The gallery records that limitation. Character design is a procedural
interpretation; exact illustration fidelity and studio-equivalent CGI quality
are not certified. The previously recorded account-holder grant and accepted
reference-rights release exception are retained, not converted into a claim of
third-party permission or exclusive copyright. See `LICENSES.md` and asset ledgers.

Narration uses licensed stock Kokoro `am_michael`, with no voice identity clone.
Original synthesized score/foley and voice timings are included. Metadata and
playback tests are distinguished from human listening and aesthetic judgments.

The optional promotional edit uses genuine previously captured AltWing homepage,
WingMatch and responsive Lost Sensor Lab footage with its existing provenance.
No new production interaction is needed. Fictional Wings are not advertised as
website superpowers. NASA does not endorse this fictional lunar-prison story.
