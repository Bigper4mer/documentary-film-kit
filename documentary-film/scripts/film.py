"""Project-local stage receipts. External providers are operated by the host skill."""
import argparse
import hashlib
import json
import re
import sqlite3
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

STAGES = ("brief", "storyboard", "narration", "visuals", "animation", "edit",
          "mix", "qa", "thumbnail", "delivery")
SWITCHES = ("references", "captions", "music", "effects", "motion", "thumbnail",
            "paid_generation", "upload", "cleanup")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1048576), b""):
            h.update(part)
    return h.hexdigest()


def read(path):
    return json.loads(path.read_text())


def project(root):
    c = read(root / "film.json")
    for key in ("topic", "audience", "brand", "width", "height", "fps", "frames", "switches"):
        if not c.get(key):
            raise ValueError("Supply a value for " + key)
    if set(c["switches"]) != set(SWITCHES) or any(type(v) != bool for v in c["switches"].values()):
        raise ValueError("Supply one boolean for each documented feature")
    for k in ("width", "height", "fps", "frames"):
        if type(c[k]) != int or c[k] < 1:
            raise ValueError("Expected a positive integer for " + k)
    return c


def stage_list(c):
    return [s for s in STAGES if not (s == "animation" and not c["switches"]["motion"]
                                      or s == "thumbnail" and not c["switches"]["thumbnail"])]


def connection(root):
    db = sqlite3.connect(root / ".film-state.sqlite", isolation_level=None)
    db.execute("CREATE TABLE IF NOT EXISTS stages (name TEXT PRIMARY KEY, path TEXT, hash TEXT, config TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS actions (id TEXT PRIMARY KEY, kind TEXT, scope TEXT, receipt TEXT)")
    return db


def status(db, root, c):
    needed = stage_list(c)
    for i, name in enumerate(needed):
        row = db.execute("SELECT path, hash, config FROM stages WHERE name=?", (name,)).fetchone()
        if not row or not (root / row[0]).is_file() or row[1] != digest(root / row[0]) or row[2] != digest(root / "film.json"):
            return needed[i:]
    return []


def inside(root, value):
    p = (root / value).resolve()
    if root not in p.parents or not p.is_file() or not p.stat().st_size:
        raise ValueError("Expected a nonempty project file: " + str(value))
    return p


def probe(root, c, value):
    media = inside(root, value)
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames",
        "-show_streams", "-of", "json", str(media)]))
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
    expected = (c["width"], c["height"], Fraction(c["fps"]), c["frames"])
    actual = (video.get("width"), video.get("height"), Fraction(video.get("avg_frame_rate", "0")),
              int(video.get("nb_read_frames", 0)))
    if actual != expected or not audio:
        raise ValueError(f"Export differs from approved timeline: actual {actual}, expected {expected}, audio {bool(audio)}")
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(media), "-map", "0:v:0",
                    "-map", "0:a:0", "-f", "null", "-"], check=True)
    return {"sha256": digest(media), "dimensions": list(actual[:2]), "frames": actual[3],
            "fps": str(actual[2]), "audio_channels": audio["channels"], "decoded": True}


def run(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("next")
    record = sub.add_parser("record")
    record.add_argument("stage", choices=STAGES)
    record.add_argument("file")
    qa = sub.add_parser("probe")
    qa.add_argument("file")
    for cmd in ("reserve", "settle"):
        act = sub.add_parser(cmd)
        act.add_argument("kind", choices=("paid_generation", "upload", "cleanup"))
        act.add_argument("scope", help="A JSON scope file inside the project")
        if cmd == "settle":
            act.add_argument("receipt", help="Provider job ID, saved video ID or verified cleanup entry")
    a = parser.parse_args(argv)
    root = a.root.resolve()
    c = project(root)
    with connection(root) as db:
        db.execute("BEGIN IMMEDIATE")
        if a.command in ("reserve", "settle"):
            scope_path = inside(root, a.scope)
            scope = read(scope_path)
            if not isinstance(scope, dict) or not scope.get("target") or not re.fullmatch(r"[0-9a-f]{64}", str(scope.get("input_sha256", ""))):
                raise ValueError("Scope needs target and input_sha256")
            key = hashlib.sha256(json.dumps([a.kind, scope], sort_keys=True).encode()).hexdigest()
            existing = db.execute("SELECT receipt FROM actions WHERE id=?", (key,)).fetchone()
            if a.command == "reserve":
                if existing:
                    return {"action": "reuse" if existing[0] else "reconcile", "receipt": existing[0], "id": key}
                if not c["switches"][a.kind]:
                    raise ValueError("Disabled capability: " + a.kind)
                approvals = read(root / "approvals.json")
                if not any(v.get("kind") == a.kind and v.get("scope") == scope and v.get("authority")
                           for v in approvals):
                    raise ValueError("Missing recorded user authorization for exact scope")
                db.execute("INSERT INTO actions VALUES(?,?,?,NULL)", (key, a.kind, json.dumps(scope)))
                return {"action": "submit_once", "id": key}
            if not existing or not a.receipt.strip() or (existing[0] and existing[0] != a.receipt):
                raise ValueError("Reconcile reservation before recording a different external result")
            db.execute("UPDATE actions SET receipt=? WHERE id=?", (a.receipt, key))
            return {"action": "recorded", "id": key}
        if a.command == "probe":
            return probe(root, c, a.file)
        pending = status(db, root, c)
        if a.command == "next":
            return {"next": pending[0] if pending else None, "remaining": pending}
        if not pending or pending[0] != a.stage:
            raise ValueError(f"Expected next stage {pending[:1]}, requested {a.stage}")
        artifact = inside(root, a.file)
        if a.stage in ("edit", "mix"):
            probe(root, c, a.file)
        if a.stage == "qa":
            report = read(artifact)
            if report.get("decoded") is not True or report.get("sha256") != db.execute(
                    "SELECT hash FROM stages WHERE name='mix'").fetchone()[0]:
                raise ValueError("QA must identify and decode this exact mixed master")
        if a.stage == "delivery":
            receipt = read(artifact)
            if receipt.get("mode") not in ("local", "youtube"):
                raise ValueError("Delivery mode must identify local or youtube")
            master = inside(root, receipt.get("master", ""))
            if digest(master) != db.execute("SELECT hash FROM stages WHERE name='mix'").fetchone()[0]:
                raise ValueError("Delivery must use the exact approved mixed master")
            if c["switches"]["captions"]:
                inside(root, receipt.get("captions", ""))
            if c["switches"]["thumbnail"]:
                thumbnail = inside(root, receipt.get("thumbnail", ""))
                if digest(thumbnail) != db.execute("SELECT hash FROM stages WHERE name='thumbnail'").fetchone()[0]:
                    raise ValueError("Delivery thumbnail differs from the recorded cover")
            if receipt["mode"] == "youtube":
                if not c["switches"]["upload"]:
                    raise ValueError("Upload capability is disabled")
                expected = ("url", "channel", "visibility", "observed_at", "playback_evidence",
                            "video_id", "observed_height")
                if not all(receipt.get(k) for k in expected) or receipt["observed_height"] < c["height"]:
                    raise ValueError("Supply saved channel, visibility, URL, quality and playback evidence")
                if c["switches"]["captions"] and not receipt.get("captions_verified"):
                    raise ValueError("Verify the saved captions in the actual player")
                if c["switches"]["thumbnail"] and not receipt.get("thumbnail_verified"):
                    raise ValueError("Verify the saved cover in Studio")
                scopes = [json.loads(scope) for (scope,) in db.execute(
                    "SELECT scope FROM actions WHERE kind='upload' AND receipt=?", (receipt["video_id"],))]
                if not any(s.get("input_sha256") == digest(master) and s.get("visibility") == receipt["visibility"]
                           and s.get("target") == receipt["channel"] for s in scopes):
                    raise ValueError("Release does not match a settled upload reservation for this file, channel and visibility")
        # A replacement invalidates all downstream evidence, even if its filename stayed the same.
        db.executemany("DELETE FROM stages WHERE name=?", [(s,) for s in pending])
        db.execute("INSERT INTO stages VALUES(?,?,?,?)", (a.stage, str(artifact.relative_to(root)), digest(artifact), digest(root / "film.json")))
        return {"recorded": a.stage}


if __name__ == "__main__":
    try:
        print(json.dumps(run(), indent=2))
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError, sqlite3.Error) as exc:
        sys.exit(str(exc))
