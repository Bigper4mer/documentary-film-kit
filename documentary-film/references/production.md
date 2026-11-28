# Operating a film project

Keep one working directory per episode. The project config sets audience, brand, frame count, integer FPS, width and height. Add brand-DNA fields for palette, type licenses, tone, logo, character/voice targets and source priorities. Record each source's owner, use, rights, date, URL or private ID and file hash. Every reference image starts as reference-only. For variable-rate camera sources explicitly conform to the chosen edit cadence. Keep original plate dimensions and audio timestamps. Express edits as zero-based, end-exclusive frame intervals.

Use one decision a director can answer quickly at a time. “Does this board tell the right story?” precedes generating missing shots. “Use this voice?” applies only when the voice is changing. “Accept this cut / Revise a shot” applies to the exact render. Allow free text. When an answer and approval already exist, continue. A disabled feature should route to a sensible fallback with its reason in the delivery notes.

| Stage | Read | Save and inspect |
| --- | --- | --- |
| Brief | Topic, intended viewer, brand DNA, references and rights | One viewer question, evidence for claims, target runtime and delivery |
| Storyboard | Brief and cleared source inventory | Shot table with exact spoken words, teaching point, visual, intended duration, source and transition; reserve reading time |
| Narration | Approved script or supplied performance | Accepted audio take, transcript and word timings; verify the audible phrase at each edit |
| Visuals | Board and accepted voice | Source selections or single generated keyframes. Inspect color, light, physical scale, proportions, label and clearance at normal size |
| Animation | Accepted frames, cue words, actual timings | Shot plates or authored project. Seek renders to frame/fps; premeasure labels; reveal a figure on the spoken word and hold; use stable source plates for relative motion |
| Edit | Plates and voice | Playable first cut with audio, captions or sidecar and native-raster type; inspect returns on both sides of each actual cut |
| Mix | Accepted picture, narration, music and effects | Playable mixed master and retained stems; check accents at contact, stereo and mono, intelligibility, room tone, silence, headroom, true peak and loudness |
| QA | Exact mixed master | Machine decode + hash, then full 1× playback with sound, timecoded visual and audio findings and frame evidence; after repairs inspect the new export |
| Thumbnail | Final film, cleared art, title promise | One finished cover and a phone-size inspection; leave player time badge room |
| Delivery | Accepted master, thumbnail, captions and publishing scope | Local player/master or verified remote ID, URL, visibility, saved thumbnail and captions, highest processed quality and actual playback. Record cleanup separately |

A stage can comprise several files. Record its principal artifact; where multiple rights, caption, sound or source files are consequential, include their hashes in a companion manifest, review it and invalidate dependent stages on changes. The CLI enforces dimensions, exact FPS/count and both decoded streams on edit/mix. QA receipts bind to the mixed master. A CLI receipt establishes artifact identity, never subjective review, rights ownership or spend authorization.

### External actions

Put the current user's exact approval in approvals.json as an array of objects with kind, scope and authority. Each scope must include target and input_sha256; add provider/model, take count, spend ceiling and prompt/keyframe hashes for a generation, channel/visibility for release, or verified absolute delivery pathname and master hash for cleanup. Scope is exact JSON equality. Use the identical scope file for reservations and settlements.

Run film.py PROJECT reserve KIND SCOPE.json. A submit_once result permits the one approved invocation. Immediately log the external request ID with settle KIND SCOPE.json RECEIPT. Reuse returns the previous receipt. Reconcile means an interruption occurred after reservation; find the existing request in provider history or Studio before doing anything else. If its status cannot be determined, stop with the target, scope key and last observation. Reserve once before mutating; SQLite serializes reservations across local workers. Persist the database and approval file outside distributed source; do not delete them to clear a failure. If a confirmed provider failure requires another billed attempt, seek or reuse exact explicit attempt authorization and use an identified next attempt in the scope. Local deterministic fixes get one repair and recheck per defect before diagnosis changes. Bound external calls to the documented scope.

Use reserve for cleanup only after the final saved channel, visibility, cover, captions and actual highest-quality player match the approved master delivery. Verify the delivery file's exact SHA and resolved path immediately before deletion; keep working master, sources, thumbnail and evidence. Unknown status or a mismatched hash leaves the file in place. Never use a version glob to clean.

### Configuration overrides

All nine switches start enabled. Setting references=false skips ingestion of optional inspiration; captions=false omits the caption render and sidecar; music=false omits the score; effects=false omits foley/sweeteners; motion=false skips the animation stage and edits original stills/footage; thumbnail=false skips cover production; paid_generation=false uses supplied media or local authoring; upload=false yields local delivery; cleanup=false retains all delivery copies. Execution of music, captions, references and effects belongs to the selected creative adapter. The offline harbor smoke test exposes motion on/off only. A capable provider still needs approved access and scoped action authorization. Unexpected inputs during production return to the relevant stage. For elapsed-runtime/reframe changes, update the config and revalidate stages.

### Receipt schema

A local delivery JSON contains mode=local, master (project-relative file), captions (when enabled) and thumbnail (when enabled). A youtube receipt also records url, channel, visibility, video_id, observed_at, observed_height (integer raster height), playback_evidence, captions_verified and thumbnail_verified when applicable. On upload, scope.target is the exact channel identity, scope.visibility the exact saved visibility, scope.input_sha256 the approved master SHA-256. Settle against the saved video ID. The checker links the receipt to that settled reservation and the exact files. It verifies a recorded observation, so retain an actual Studio/player evidence record.
