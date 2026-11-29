# Production library

![Eight production assets including the packing bench, printer body, receipt ribbon and torn-paper layer](assets-preview.jpg)

Use this folder when a new episode reaches a specific production decision. The assets and prompts come from an earlier parcel-terminal film. The Harbor Notebook gallery shows the same review method applied to an independent topic.

| When you’re working on… | Open this |
| --- | --- |
| Brief and schedule | [Editable creative brief](skills/gsap-ad-studio/assets/brief.example.json) and [frame-indexed storyboard](templates/storyboard.csv) |
| Charts and evidence | [PerfectChart method](skills/perfectchart/SKILL.md), [worked supplier example](skills/perfectchart/worked-example.txt), [chart data](templates/chart.csv) and [source ledger](templates/source-ledger.csv) |
| Keyframes and prop layers | [Recorded prompt library](prompts/recorded.json), [asset inventory and source hashes](assets.json), and [shot handoff](templates/shot-handoff.md) |
| Acting, physical contact and continuity | [Refined prompt patterns](prompts/refinements.md) and [timecoded review sheet](templates/review.csv) |
| Motion | [GSAP starter](skills/gsap-ad-studio/assets/starter), [timeline skill](skills/gsap-timeline/SKILL.md), [performance skill](skills/gsap-performance/SKILL.md) and [five Opus motion references](templates/opus/README.md) |
| Audio, QA and delivery | [Mix cue sheet](templates/mix-cues.csv), [local receipt](templates/release-receipt.example.json) and [finished sample with captions](sample/) |
| Specialist selection | [Human-readable inventory](specialists.md) or [machine-readable catalog](specialists.json). Bundled guides are optional reading. Host-only specialists can be located with the checker below. |

**Try a real revision.** Open [the initial printer photograph](assets/printer.webp), then compare the [isolated printer](assets/printer-cutout.webp) and [continuous receipt ribbon](assets/receipt-ribbon.webp). Look up those three IDs in the recorded prompts. The later assets let an editor hold the hardware still, register the paper to the slot and reveal just the words the narrator is discussing. The [torn-paper matte](assets/dream-paper.webp) retains alpha for compositing.

For the opposite problem, compare the two matched truck keyframe prompts with their separate movement prompts. Each has a distinct physical end state. The terminal contact sheets are historical production plates. Use only the intended panel in a cut. The operator’s score brief was a planning artifact; local and provider returns require their own review.

## Specialist access and verification

A bundled specialist lives under `skills/<name>/`. Read it in context. Dependencies inside a specialist, including Remotion or a generation provider, belong to that workflow. For the GSAP starter, copy its folder to your episode, install the dependencies in its package.json and run `npm run vendor` before the Hyperframes commands. For the Opus components, follow their pinned upstream instructions.

Run `python3 scripts/library_check.py` from the installed documentary skill directory to verify every library file against its release hash and identify the host-only guides available locally. Pass `--skills-root PATH` (repeatable) for additional skills or plugin roots. The checker reads entrypoints; it never installs or executes a specialist. A new workstation can still use the portable stage guides without private provider accounts.

## Credits

Production workflow, original example art, production prompts and review adaptations by **Ernest Bey and Unparalleled Source**. The five Opus motion sources are by **Govindu Sasanka**. The Superpowers snapshots retain Jesse Vincent’s MIT notice. No AI Slop includes Mamdouh Aboammar’s license and third-party notices. GSAP, OpenAI, and the specification skills retain the license files in their respective folders. Exact skill copies, locally installed revisions and upstream substitutes are identified in the catalog. Protected character references, the retired character cutout, private performances, raw provider returns, third-party mood boards and reference-only images belong outside the public package.

## Tool handoffs

The generated shots used an image generator and Lovart with Kling or Seedance, according to the shot. The voice stage used supplied audio or ElevenLabs, and the score brief targeted Suno. Hyperframes, GSAP, Remotion, FFmpeg, Blender and YouTube Studio are tools outside the skill bundle. Choose the tools available to the episode. Use the matched first/last frames, timed cues and export checks as handoff contracts. Provider credentials and usage rights come from the host.
