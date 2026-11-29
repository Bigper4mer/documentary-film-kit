# GSAP, HyperFrames and picture QA

## Build or extend

Extend an existing composition using its pinned dependencies. The optional starter installs pinned GSAP, HyperFrames and Inter via npm. It provides left-aligned masks, a foreground stage, image slots, camera drift and a still close. Its bundled Inter subset covers Latin glyphs. Use licensed local font files with the actual glyph coverage for other scripts. Replace the basic starter choreography with shot-specific art direction.

From the directory containing the brief, substitute the installed skill path for /path/to/skill:

    python3 /path/to/skill/scripts/ad.py storyboard brief.json
    python3 /path/to/skill/scripts/ad.py scaffold brief.json my-ad
    cd my-ad
    npm install
    npm run vendor
    npm run lint
    npm run check

The scaffold creates a fresh editable project and copies local logo and shot images. Reference paths relative to the brief. Use approved assets and keep their provenance. After scaffolding, edit the project directly. The scaffold refuses to overwrite a directory. The starter uses one timed root with discrete shot visibility on its single timeline. Mount isolated subcompositions when the project needs independently editable shots.

Use one token source for canvas, color, type, camera, margins, easing and beats. For HTML use CSS properties and frame-indexed JS or a brief. For Remotion, use the project's frame tokens. Derive review samples from actual shot timing. Recompose alternate aspect ratios with their own composition and overlays.

## Seek contract

- Seek frame n at n/fps. Use one finite paused GSAP timeline per animated composition, registered on `window.__timelines[id]` where id matches the composition ID. Static compositions declare `data-no-timeline`. Wait for explicit `document.fonts.load()` and measurement before building. Register the finished timeline and call `window.__hfForceTimelineRebind?.()` if available.
- Set intentional, visible frame-zero CSS. Use explicit `fromTo()` endpoints and absolute positions in seconds derived from frames. Avoid overlapping writers on the same property, initial CSS transforms on GSAP-owned elements, frame-zero hide tweens, timers, unseeded randomness, CSS transitions and late fetches. Cold, forward and backward seeks should produce the same image. Test callbacks under the renderer's seek behavior.
- Animate transforms, opacity and masks. Avoid layout animation and animated large blurs. Use SplitText after fonts when splitting helps. For fixed canvas capture prefer fixed line breaks or disable responsive auto-splitting. If responsive splitting is necessary, build in onSplit and retest cold seeks.
- Use explicit clip times and descriptive IDs. Put coordinated content in timed scenes. Mount true subcompositions via `data-composition-src` with their own timeline and duration. Give every timed media element start and duration, and trim with `data-media-start`. Let HyperFrames own playback. Declare video audio explicitly and animate a wrapper around the media.
- In Remotion drive motion from `useCurrentFrame` and block for fonts and media. When using GSAP geometry, explicitly seek the paused timeline on each frame.
- For official logos, use original component masks or same-pivot SVG path matches. For MorphSVG, keep stable coordinates and land on the exact approved mark. For DrawSVG, validate path lengths and remove conflicting dash styles. Match on silhouette, key point or direction when it makes the visual argument clearer.

## Motion and readability

- Named easing starting points in cubic-bezier control points. Decisive enter (.22,1,.36,1), larger settle (.32,.72,0,1), headline reveal (.19,1,.22,1), exit (.3,0,.8,.15), tactile press (.25,.46,.45,.94,1), match movement (.645,.045,.355,1). Pin plugins to the same GSAP version as core. Choose easing by distance and intent.
- Try tactile interactions at 0.10–0.16 s, standard UI at 0.20–0.32 s, camera moves at 0.35–0.50 s, masked headlines at 0.45–0.65 s. For UI entrances use ~28–48 px travel on a 1080-wide canvas or a full masked cap height. Permit a deliberate whip or overshoot where comedy needs it. Exit in reading order and keep a line stable during reading.
- Portrait design budgets at 1080×1920. Organic x 60–930, y 180–1540 with captions above y 1520. Conservative paid x 120–888 and y 288–1248, with x ≤780 below y 840. The starter's paid rectangle uses x 120–780 throughout. Verify current platform overlays when a target placement is known. For 1920×1080 start at a 5% inset. Protect product details, logos, captions and CTA.
- Use tangible source materials for shots that need them. Cut out approved photos, use actual product footage or build 3D on brand geometry. Keep credible scale, contact, lighting and identity. Track wordmarks to surfaces with proper perspective. In a verification beat make the status change visible and timed to the triggering action.

## Motion library and external clips

Catalog blocks are optional. Check the current HyperFrames registry before adding a block. With Opus Motion Library, inspect the motion from its library root using `node cli/mgl.mjs info <motion>`. Export with reviewed brand props. Use `node cli/mgl.mjs export <motion> --as webm-alpha` for overlays and `--as mp4` for opaque plates. Check the local CLI's format, output, frame and prop flags. Test alpha in an actual composite and use an alpha-capable decoder when probing. Save props and check licensing. Consider Curl Flow for a plate, Kinetic Type Slam for a reading beat, Device Mockup for proof, and Achievement Unlock for a payoff when they serve the shot. Trim derived assets to the main frame clock.

## Gates

1. Run `npx hyperframes doctor` for new toolchains. Run `npx hyperframes lint` and `npx hyperframes check` or the pinned version's `validate`. Resolve structural and relevant visual warnings. Use the installed CLI's help to confirm flags.
2. Use the seconds list printed by the storyboard helper in `npx hyperframes snapshot --at <seconds-list>`. Inspect frame 0, scene boundaries, peak frames, densest UI, protected holds and final CTA at native and phone sizes. For seek-sensitive animation, sample the same frames in both seek orders and on cold start. Check kerning, occlusion, perspective and focus.
3. Render `npx hyperframes render --fps <fps> --quality draft --output renders/draft.mp4`. Review at normal speed with sound, muted and audio-only. For a requested or approved final, use the supported quality option or authorized Docker path. Recent versions use `delivery` and some older versions use `high`. Confirm flags, image, fonts and resources before claiming reproducibility.
4. Run `ad.py verify brief.json <picture.mp4>` to check width, height, rate, decoded count and cadence. With `--alternate <other.mp4>`, it compares decoded frame hashes. Stream-copy the single picture into each audio version for exact matches. File checks do not certify design or audio synchronization.

Primary references: [HyperFrames CLI](https://github.com/heygen-com/hyperframes/blob/main/docs/developers/cli.mdx), [HyperFrames rendering](https://github.com/heygen-com/hyperframes/blob/main/docs/guides/rendering.mdx), [GSAP plugin guidance](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-plugins).
