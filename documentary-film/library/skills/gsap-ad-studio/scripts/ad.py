#!/usr/bin/env python3
"""Validate a timed ad brief, scaffold a HyperFrames project, or verify a render."""
import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from string import Template

STARTER = Path(__file__).resolve().parents[1] / "assets" / "starter"
PALETTE = {"bg": "#F7F5F0", "ink": "#221C25", "accent": "#74392B", "muted": "#57515B"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".avif"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def field(mapping, key):
    value = mapping.get(key)
    require(isinstance(value, str) and value.strip(), f"{key} must contain text")
    return value.strip()


def read_brief(path):
    brief = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(brief, dict), "Brief must be an object")
    for key in ("brand", "offer", "audience", "concern", "cta"):
        field(brief, key)
    for key in ("width", "height", "fps", "frames"):
        require(type(brief.get(key)) is int and brief[key] > 0, f"{key} must be a positive integer")
    require(brief["width"] % 2 == brief["height"] % 2 == 0, "Use even video dimensions")
    safe_zone = brief.get("safe_zone", "organic")
    require(safe_zone in {"organic", "paid"}, "safe_zone must be organic or paid")
    palette = brief.get("colors", {})
    require(isinstance(palette, dict) and set(palette) <= set(PALETTE), "Use colors bg, ink, accent and muted")
    for value in palette.values():
        require(isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value), "Use six-digit hex colors")
    claims = brief.get("claims", {})
    require(isinstance(claims, dict), "claims must be an object")
    for claim in claims.values():
        require(isinstance(claim, dict), "Each claim must be an object")
        field(claim, "text")
        field(claim, "source")
        require(claim.get("status") in {"confirmed", "illustrative", "unverified"}, "Invalid claim status")
    shots = brief.get("shots")
    require(isinstance(shots, list) and shots, "Include at least one shot")
    cursor = 0
    seen = set()
    for shot in shots:
        require(isinstance(shot, dict), "Each shot must be an object")
        key = field(shot, "id")
        require(re.fullmatch(r"[a-z][a-z0-9-]*", key) and key not in seen, f"Invalid or duplicate shot ID {key}")
        seen.add(key)
        start, end = shot.get("start"), shot.get("end")
        require(type(start) is int and type(end) is int and start == cursor and start < end <= brief["frames"],
                f"{key} must begin at frame {cursor} and have a valid exclusive end")
        cursor = end
        for name in ("headline", "visual", "motion", "sound", "handoff"):
            field(shot, name)
        for name in ("detail", "voice"):
            require(isinstance(shot.get(name, ""), str), f"{key} {name} must be text")
        review = shot.get("review")
        require(isinstance(review, list) and review and all(type(f) is int and start <= f < end for f in review),
                f"{key} needs at least one review frame inside its shot")
        references = shot.get("claims", [])
        require(isinstance(references, list) and
                all(isinstance(c, str) and c in claims and claims[c]["status"] != "unverified"
                    for c in references), f"{key} references an absent or unverified claim")
    require(cursor == brief["frames"], "Last shot must end at the total frame count")
    hold = brief.get("hold_from", shots[-1]["start"])
    require(type(hold) is int and shots[-1]["start"] <= hold < cursor, "hold_from must land inside the last shot")
    return brief


def seconds(frame, fps):
    return f"{frame / fps:.12f}".rstrip("0").rstrip(".")


def storyboard(brief):
    fps = brief["fps"]
    def md(text):
        return " ".join(html.escape(str(text)).replace("|", "&#124;").split())
    lines = [
        f"# {md(brief['brand'])} · {md(brief['offer'])}",
        "",
        f"{brief['width']}×{brief['height']} · {fps} fps · {brief['frames']} frames",
        "",
        f"**Audience** {md(brief['audience'])}",
        f"**Buyer concern** {md(brief['concern'])}",
        f"**CTA** {md(brief['cta'])}",
        "",
        "| Shot | Frames [start, end) | On-screen copy | Voice | Visual action | Sound | Handoff | Claim IDs | Review |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for beat in brief["shots"]:
        values = [beat["id"], f"{beat['start']}–{beat['end']}",
                  " / ".join(s for s in (beat["headline"], beat.get("detail")) if s),
                  beat.get("voice") or "—", f"{beat['visual']} · {beat['motion']}", beat["sound"],
                  beat["handoff"], ", ".join(beat.get("claims", [])) or "—", ", ".join(map(str, beat["review"]))]
        lines.append("| " + " | ".join(map(md, values)) + " |")
    if brief.get("claims"):
        lines += ["", "## Claim sources", ""]
        for key, claim in brief["claims"].items():
            lines.append(f"- **{md(key)}** ({md(claim['status'])}) {md(claim['text'])} — {md(claim['source'])}")
    samples = {0, brief["frames"] - 1, brief.get("hold_from", brief["shots"][-1]["start"])}
    for beat in brief["shots"]:
        samples.update(beat["review"])
        samples.update({beat["start"], beat["end"] - 1})
    lines.extend(["", "Snapshot seconds", "", "    " + ",".join(seconds(f, fps) for f in sorted(samples)), ""])
    return "\n".join(lines)


def local_image(parent, value):
    require(isinstance(value, str) and value and not Path(value).is_absolute(), "Images need local relative paths")
    source = (parent / value).resolve()
    require(source.is_relative_to(parent) and source.is_file() and source.suffix.lower() in IMAGE_EXTENSIONS,
            f"Missing or unsupported project image: {value}")
    return source


def scaffold(brief_path, brief, destination):
    require(not destination.exists() and not destination.is_symlink(), f"Output already exists: {destination}")
    parent = brief_path.resolve().parent
    images = {}
    if brief.get("logo"):
        images["brand-logo"] = local_image(parent, brief["logo"])
    for shot in brief["shots"]:
        if shot.get("image"):
            images["shot-" + shot["id"]] = local_image(parent, shot["image"])
    destination.mkdir(parents=True)
    assets = destination / "assets"
    assets.mkdir()
    for key, source in images.items():
        shutil.copyfile(source, assets / (key + source.suffix.lower()))

    output = json.loads(json.dumps(brief))
    def image_path(key):
        return f"assets/{key}{images[key].suffix.lower()}"

    sections = []
    last = len(brief["shots"]) - 1
    for i, shot in enumerate(output["shots"]):
        ending = i == last
        shot_id = shot["id"]
        image = ""
        if "shot-" + shot_id in images:
            shot["image"] = image_path("shot-" + shot_id)
            image = f'<img class="hero" src="{shot["image"]}" alt="">'
        elif ending and "brand-logo" in images:
            output["logo"] = image_path("brand-logo")
            image = f'<img class="mark" src="{output["logo"]}" alt="{html.escape(brief["brand"])}">'
        headline = "\n          ".join(
            f'<span class="mask" data-layout-allow-overflow><span class="line">{html.escape(line)}</span></span>'
            for line in shot["headline"].splitlines() if line.strip()
        )
        detail = html.escape(shot.get("detail") or (brief["cta"] if ending else ""))
        sections.append(f'''    <section id="shot-{shot_id}" class="beat{' closing' if ending else ''}"
      data-first-frame="{shot['start']}" data-end-frame="{shot['end']}">
      <div class="stage">{image}</div>
      <div class="copy">
        <p class="eyebrow">{html.escape(brief["brand"])}</p>
        <h1>{headline}</h1>
        <p class="detail">{detail}</p>
      </div>
    </section>''')
    if "brand-logo" in images:
        output["logo"] = image_path("brand-logo")

    width, height, fps = (brief[k] for k in ("width", "height", "fps"))
    hold = brief.get("hold_from", brief["shots"][-1]["start"])
    palette = {**PALETTE, **brief.get("colors", {})}
    colors = "".join(f"--{name}:{value};" for name, value in palette.items())
    dimensions = f"--canvas-w:{width}px;--canvas-h:{height}px;--u:{min(width, height) / 1080:.6f}px;"
    css = f'<style>#ad {{ {dimensions}{colors} }}</style>'
    orientation = "portrait" if height > width else "landscape"
    substitutions = dict(title=html.escape(brief["brand"]), width=width, height=height, fps=fps,
                         duration=seconds(brief["frames"], fps), hold=hold,
                         layout=f"{orientation} {brief.get('safe_zone', 'organic')}", tokens=css,
                         shots="\n".join(sections))
    content = Template((STARTER / "index.html").read_text()).substitute(substitutions)
    (destination / "index.html").write_text(content, encoding="utf-8")
    for name in ("frame.css", "motion.js", "vendor.mjs", "package.json", "hyperframes.json"):
        shutil.copyfile(STARTER / name, destination / name)
    (destination / "brief.json").write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (destination / "storyboard.md").write_text(storyboard(output), encoding="utf-8")
    (destination / ".gitignore").write_text("node_modules/\n.hyperframes/\nrenders/\n")


def probe(brief, movie):
    command = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-show_frames",
               "-show_entries", "stream=width,height,avg_frame_rate,time_base:frame=best_effort_timestamp",
               "-of", "json", str(movie.resolve())]
    raw = json.loads(subprocess.check_output(command))
    streams, frames = raw.get("streams", []), raw.get("frames", [])
    require(len(streams) == 1, f"{movie}: missing video stream")
    stream = streams[0]
    require((stream["width"], stream["height"]) == (brief["width"], brief["height"]), f"{movie}: canvas mismatch")
    require(Fraction(stream["avg_frame_rate"]) == brief["fps"], f"{movie}: frame rate mismatch")
    require(len(frames) == brief["frames"], f"{movie}: got {len(frames)} frames, expected {brief['frames']}")
    require(all("best_effort_timestamp" in frame for frame in frames), f"{movie}: presentation timestamps missing")
    ticks = [int(frame["best_effort_timestamp"]) for frame in frames]
    tick_size = Fraction(stream["time_base"])
    require(all(b > a for a, b in zip(ticks, ticks[1:])), f"{movie}: timestamps are not increasing")
    require(all(abs((tick - ticks[0]) * tick_size - Fraction(i, brief["fps"])) <= tick_size
                for i, tick in enumerate(ticks)), f"{movie}: nonconstant video cadence")
    print(f"{movie}: {stream['width']}x{stream['height']}, {brief['fps']} fps, {len(frames)} decoded frames, constant cadence.")


def picture_hashes(movie):
    cmd = ["ffmpeg", "-v", "error", "-i", str(movie.resolve()), "-map", "0:v:0", "-an",
           "-pix_fmt", "yuv420p", "-f", "framemd5", "-"]
    return [line.rsplit(",", 1)[-1].strip() for line in subprocess.check_output(cmd, text=True).splitlines()
            if line and not line.startswith("#")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("storyboard", "scaffold", "verify"):
        command = sub.add_parser(name)
        command.add_argument("brief", type=Path)
        if name == "scaffold":
            command.add_argument("directory", type=Path)
        elif name == "verify":
            command.add_argument("movie", type=Path)
            command.add_argument("--alternate", type=Path)
    args = parser.parse_args()
    try:
        brief = read_brief(args.brief)
        if args.command == "storyboard":
            print(storyboard(brief))
        elif args.command == "scaffold":
            scaffold(args.brief, brief, args.directory)
            print(f"Scaffolded {args.directory}")
        else:
            probe(brief, args.movie)
            if args.alternate:
                probe(brief, args.alternate)
                hashes = picture_hashes(args.movie)
                require(len(hashes) == brief["frames"] and hashes == picture_hashes(args.alternate),
                        "Alternates differ in decoded YUV420 picture")
                print("Alternate has matching decoded YUV420 picture on every frame.")
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
