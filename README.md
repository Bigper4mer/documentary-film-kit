# Documentary Film Kit

**A portable Codex skill by Ernest Bey and Unparalleled Source.** Bring a topic, an audience and the media you have. Work from the first storyboard to a checked film, a readable cover and a delivery record. Use your own visual identity or make the film unbranded.

[Watch the sample](https://bigper4mer.github.io/documentary-film-kit/) · [Get the skill](https://github.com/Bigper4mer/documentary-film-kit/releases/tag/v1.1.0) · [Production specification](SPEC.md) · [Credits](documentary-film/CREDITS.md)

[![Reading the tide. An illustrated lighthouse and a setting sun above an engraved sea.](showcase/poster.jpg)](https://bigper4mer.github.io/documentary-film-kit/)

**Reading the tide** · 21 seconds · 720p · Stereo

Watch a tide rise four graduations on a harbor staff. At the final reading, the camera holds long enough to count them. The picture carries the explanation. Original synthesized music and surf accompany the cut. [Download the MP4](https://github.com/Bigper4mer/documentary-film-kit/releases/download/v1.0.0/reading-the-tide.mp4)

## Inside the downloadable skill

The [production library](documentary-film/library/README.md) ships in the ZIP. Open the [specialist catalog](documentary-film/library/specialists.md), [actual generation and score briefs](documentary-film/library/prompts/recorded.json), [refined prompts](documentary-film/library/prompts/refinements.md), [source plates](documentary-film/library/assets.json) and [editable templates](documentary-film/library/templates). The finished sample, captions and review plates also travel with the installation.

## Install and start a film

1. Download [documentary-film.zip](https://github.com/Bigper4mer/documentary-film-kit/releases/download/v1.1.0/documentary-film.zip) and extract it.
2. Place the extracted `documentary-film` folder inside `~/.codex/skills/`, or the `skills` folder under your configured `CODEX_HOME`. Look for `skills/documentary-film/SKILL.md`. If an edition is already installed, compare the two folders before replacing it.
3. Open a fresh Codex chat and supply your topic. Add a brand guide or reference images if you have them.

> Use $documentary-film to explain how a tide gauge works to first-time harbor visitors. Use my footage and a neutral visual identity. Show me the narration and storyboard before animation. Deliver the film locally.

The skill coordinates the editing and media tools available in your environment. Python 3.9+ runs its project ledger. FFmpeg and FFprobe check the export. The example below runs locally without a provider account.

## Inside the review room

**1 · Storyboard**

Does the sequence teach one observable action? Start wide to establish the harbor, move to the gauge and hold on the mark the viewer should read.

![Three original pencil-style boards for the harbor, rising water and held reading.](showcase/storyboard.jpg)

**2 · Picture and motion**

At five seconds the surface meets 2.0 m. Halfway through the rise it crosses 2.2 m. It settles at 2.4 m. Compare the pointer with the tick marks while the labels remain still.

![Timed frames at five, seven and a half, and ten seconds showing the rising measurement.](showcase/picture-review.jpg)

**3 · Mix and delivery**

Listen for the higher note as the level settles. The final chord decays under the credit card. The strip below shows the waveform of the original mix. [Play the finished sequence](https://bigper4mer.github.io/documentary-film-kit/#film).

![Three final frames and the stereo mix's left-channel peak envelope.](showcase/mix-review.jpg)

## Run the companion exercise

The small narrated exercise is a separate four-second film. It creates artwork, local speech, music, captions, a master and a receipt. Install Pillow 10.1+ in your Python environment, FFmpeg with H.264/AAC support, and a local voice (`say` on macOS or `espeak-ng`/`espeak` on Linux).

```sh
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/documentary-film"
python3 "$skill_dir/examples/make_demo.py" ./harbor
python3 "$skill_dir/scripts/film.py" ./harbor next
python3 "$skill_dir/scripts/film.py" ./harbor probe master.mp4
```

Open `harbor/master.mp4`. A complete run reports 96 decoded frames at 24 fps, stereo audio and an empty remaining-stage list. For the still route, use a fresh directory and add `--still`. To start your own episode from the terminal:

```sh
python3 "$skill_dir/scripts/start.py" ./my-film --topic "Reading a tide gauge" --audience "Visitors" --brand "Unbranded" --disable upload
python3 "$skill_dir/scripts/film.py" ./my-film next
```

## Produce, verify and resume

| When you need to… | Open |
| --- | --- |
| Define the outcome and acceptance test | [Portable production spec](SPEC.md) |
| Change features, reserve a provider action or resume a cut | [Operator guide](documentary-film/references/production.md) |
| Inspect or rebuild the illustrated public film | [Original renderer](showcase/render.py) · Python, Pillow, NumPy, FFmpeg |
| Test a disabled feature, failed export or interrupted job | [Regression tests](tests/test_workflow.py) · run `python3 -m unittest discover -s tests -v` from a checkout |
| Understand attribution and sharing | [Credits and use](documentary-film/CREDITS.md) |

An existing episode resumes in the same directory. After a provider timeout, reconcile the recorded request before submitting again. Feature switches control the planned work. Spend, external uploads and cleanup use the director’s explicit scope.
