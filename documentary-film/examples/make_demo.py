"""Render an original four-second tide diagram. All image and score material is generated locally."""
import argparse
import array
import json
import math
import shutil
import subprocess
import sys
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ("scripts" if (ROOT/"scripts/film.py").exists() else "shared/scripts")))
from film import run, SWITCHES, STAGES


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--still", action="store_true")
    a = p.parse_args()
    d = a.directory.resolve()
    d.mkdir(parents=True, exist_ok=False)
    cfg = {"topic": "Reading a tide gauge", "audience": "First-time visitors to a harbor",
           "brand": "Harbor Notebook", "width": 640, "height": 360, "frames": 96, "fps": 24,
           "switches": {s: True for s in SWITCHES}}
    cfg["switches"]["motion"] = not a.still
    write_json(d / "film.json", cfg)
    write_json(d / "approvals.json", [])
    line = "Read the water level where it meets the gauge."
    (d / "brief.md").write_text("Harbor Notebook teaches visitors to read one illustrative gauge.")
    (d / "storyboard.md").write_text("One fixed camera. Blue water rises from mark two to mark three.")
    (d / "narration.txt").write_text(line)
    if shutil.which("espeak-ng") or shutil.which("espeak"):
        subprocess.run([shutil.which("espeak-ng") or "espeak", "-s", "165", "-w", str(d/"voice.wav"), line], check=True)
    elif shutil.which("say"):
        subprocess.run(["say", "-r", "180", "-o", str(d/"voice.aiff"), line], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(d/"voice.aiff"), str(d/"voice.wav")], check=True)
    else:
        sys.exit("Install espeak-ng for the local narration demo; then rerun into a fresh directory.")
    (d / "captions.vtt").write_text("WEBVTT\n\n00:00:00.100 --> 00:00:03.850\n" + line + "\n")
    def frame(n):
        f = Image.new("RGB", (640,360), "#142d38")
        g = ImageDraw.Draw(f)
        title = ImageFont.load_default(size=32)
        small = ImageFont.load_default(size=18)
        g.text((36,26), "Reading a tide gauge", fill="#ffe3a3", font=title)
        g.text((38,73), "HARBOR NOTEBOOK  /  FIELD STUDY", fill="white", font=small)
        h = 193 if a.still else round(238 - 45 * min(1, n/64))
        g.rectangle((0,h,640,360), fill="#21758a")
        g.rectangle((430,105,489,320), fill="#f0e2c7")
        for k in range(5):
            y = 283-k*45
            g.line((430,y,451,y), fill="#162e39", width=3)
            g.text((458,y-9),str(k+1), fill="#162e39", font=small)
        g.line((0,h,430,h), fill="#9de2dd", width=3)
        return f
    frame(95).save(d/"gauge.png")
    frame(62).save(d/"thumbnail.jpg", quality=90)
    cmd = ["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","640x360","-r","24","-i","-",
           "-i",str(d/"voice.wav"),"-af","apad","-t","4","-c:v","libx264","-pix_fmt","yuv420p",
           "-c:a","aac","-ar","48000","-movflags","+faststart",str(d/"edit.mp4")]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as job:
        for n in range(96):
            job.stdin.write(frame(n).tobytes())
        job.stdin.close()
        if job.wait():
            raise RuntimeError("Frame encoder failed")
    # Original quiet, decaying bell under the gauge's arrival. No music service used.
    samples = array.array("h")
    for idx in range(48000*4):
        t = idx/48000
        bed = 110 * math.sin(2*math.pi*196*t) * math.sin(math.pi*t/4)**2
        bell = 0 if t < 2.67 else 650 * math.exp(-6*(t-2.67)) * math.sin(2*math.pi*392*(t-2.67))
        samples.append(round(bed + bell))
    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(str(d/"score.wav"),"wb") as w:
        w.setparams((1,2,48000,0,"NONE","not compressed"))
        w.writeframes(samples.tobytes())
    subprocess.run(["ffmpeg","-v","error","-i",str(d/"edit.mp4"),"-i",str(d/"score.wav"),
                    "-filter_complex","[0:a][1:a]amix=inputs=2:normalize=0[a]","-map","0:v","-map","[a]",
                    "-c:v","copy","-c:a","aac","-ac","2","-movflags","+faststart",str(d/"master.mp4")],check=True)
    artifacts = ["brief.md","storyboard.md","voice.wav","gauge.png","edit.mp4","edit.mp4","master.mp4",
                 "qa.json","thumbnail.jpg","delivery.json"]
    for stage, artifact in zip(STAGES, artifacts):
        if stage == "animation" and a.still:
            continue
        if stage == "qa":
            write_json(d/"qa.json",run([str(d),"probe","master.mp4"]))
        if stage == "delivery":
            write_json(d/artifact,{"mode":"local","master":"master.mp4","captions":"captions.vtt",
                                  "thumbnail":"thumbnail.jpg","publication":"not requested"})
        run([str(d),"record",stage,artifact])
    print(d/"master.mp4")


if __name__ == "__main__":
    main()
