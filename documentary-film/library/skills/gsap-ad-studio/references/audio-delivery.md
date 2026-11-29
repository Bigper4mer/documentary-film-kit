# Audio, captions and delivery

## Spot and mix

- Build cues against edit frames. Align the opening landing, proof flips, character actions, transitions and final brand lock to intentional transients. Let short rests support punchlines and reading. If a score requires visible speed jumps, edit it at phrase boundaries or replace it. Use an instrumental with the intended usage rights. Reuse a matching selected track before generating another.
- Record selected voice, authorized owner and approved delivery. Align natural takes to the shot slots and proof words. If a line does not fit, rewrite or rebalance within approved timing before heavy time stretch. Keep source dialogue in replacement-only work when required. Build SRT or VTT from the final takes and read back cue timing and punctuation.
- Keep a 48 kHz stereo master and separate music, SFX and dialogue stems, all starting at the same 00:00 and ending at the locked runtime. Where needed, create a separate ducked background. Ride music under speech offline with phrase-length fades and optional frequency-selective carving. Check for hollow pumping, lost consonants, aggressive transients, clipped breaths and tail truncation.
- Keep HyperFrames audio clip levels static using the runtime's declared volume and edge-fade fields when supported. Bake creative level automation into a local stem or master. Never tween audio volume in GSAP. Use one picture stream and a separate full-length audio master per cut. Keep the cinematic cut's effects on the same frame map.
- A practical review target for social stereo is about −14 to −16 LUFS integrated with encoded true peak at or below −1 dBTP. Match requested platform or broadcast specs instead when supplied. Measure the final AAC readback separately. Use phone-speaker, headphone and audio-only listening for speech, transitions, bass, balance and ending.

Example local remux when the picture is already final and WAVs are the exact runtime:

    ffmpeg -i picture.mp4 -i narration.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -movflags +faststart narrated.mp4
    ffmpeg -i picture.mp4 -i cinematic.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -movflags +faststart cinematic.mp4
    ffmpeg -hide_banner -i narrated.mp4 -af ebur128=peak=true -f null -

Read the integrated loudness and true peak in the final summary. Verify the samples and edits against picture rather than using a trim option to hide a mismatched master. Use the verifier's alternate-cut comparison to prove picture identity.

## Package and release

- Deliver a review or approved MP4, alternate audio versions if requested, timed captions and a thumbnail or cover when requested. Include editable sources and relevant assets within rights. Mention dimensions, fps, duration, checks and unresolved approvals. Keep render completion, technical QA, human acceptance, uploaded state and public release distinct.
- For YouTube packaging, use a clearly dated Studio benchmark if requested or available. State the criterion, such as lifetime views, and look at the actual hook, cover and opening. Separate measured views/retention/CTR from an optimizer's score. It is legitimate to report a missing benchmark or score.
- Put the buyer's main concern in a short thumbnail headline, with one image that makes it specific. Check the artwork in the target crop. Use product/category terms naturally in title and first description lines. Add useful secondary terms, one action and a small set of relevant tags. Keep price, proof and claims consistent with the film.
- For an authorized upload verify the destination account, master hash, file version and visibility. Set the current audience and disclosure fields based on facts and current official requirements. Apply the approved custom thumbnail and timed captions through the live UI when available. Verify the saved state on the exact video, reopen the thumbnail, verify the captions in the viewer and check available resolution and restrictions. Record link, ID, visibility, source and asset hashes, plus any processing still pending. Resume an existing draft if applicable. Maintain the authorized privacy setting.
- Keep provider or release approvals in the job record. Source access does not by itself authorize generation, spending, uploading or public release. Use existing approvals within scope. Avoid duplicate requests with ambiguous provider status by checking job history first.
