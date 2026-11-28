import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"documentary-film/scripts"))
from film import run, SWITCHES


class TestFilm(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.d = Path(self.scratch.name)
        self.config = {"brand":"Example", "topic":"Water", "audience":"Visitors", "width":640,
                       "height":360, "fps":24, "frames":96, "switches":dict.fromkeys(SWITCHES,True)}
        self.write("film.json",self.config)

    def write(self,name,obj):
        (self.d/name).write_text(json.dumps(obj))

    def cli(self,*args):
        return run([str(self.d),*args])

    def test_reservation_recovery(self):
        scope = {"target":"demo-private", "input_sha256":hashlib.sha256(b"one").hexdigest()}
        self.write("scope.json",scope)
        for kind in ("paid_generation","upload"):
            self.write("approvals.json",[])
            with self.assertRaisesRegex(ValueError,"authorization"):
                self.cli("reserve",kind,"scope.json")
            self.write("approvals.json",[{"kind":kind,"scope":scope,"authority":"offline test fixture"}])
            self.assertEqual(self.cli("reserve",kind,"scope.json")["action"],"submit_once")
            self.assertEqual(self.cli("reserve",kind,"scope.json")["action"],"reconcile")
            self.cli("settle",kind,"scope.json","offline-test-01")
            self.assertEqual(self.cli("reserve",kind,"scope.json")["action"],"reuse")

    def test_disabled_and_repair(self):
        self.config["switches"]["motion"]=False
        self.write("film.json",self.config)
        self.assertNotIn("animation",self.cli("next")["remaining"])
        self.write("brief.md","first")
        self.cli("record","brief","brief.md")
        self.write("board.md","shot")
        self.cli("record","storyboard","board.md")
        self.write("brief.md","revised")
        self.assertEqual(self.cli("next")["next"],"brief")
        self.cli("record","brief","brief.md")
        self.assertEqual(self.cli("next")["next"],"storyboard")

    def test_decode_failure_repair(self):
        scope = {"target":"offline", "input_sha256":hashlib.sha256(b"source").hexdigest()}
        self.write("scope.json",scope)
        for kind in ("paid_generation", "upload"):
            self.write("approvals.json",[{"kind":kind,"scope":scope,"authority":"fixture"}])
            self.assertEqual(self.cli("reserve",kind,"scope.json")["action"],"submit_once")
            self.cli("settle",kind,"scope.json","fixture-id")
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=size=320x180:rate=24",
                        "-f","lavfi","-i","anullsrc","-t","4","-c:v","libx264","-c:a","aac",
                        str(self.d/"wrong.mp4")],check=True)
        with self.assertRaisesRegex(ValueError,"Export differs"):
            self.cli("probe","wrong.mp4")
        subprocess.run(["ffmpeg","-v","error","-i",str(self.d/"wrong.mp4"),"-vf","scale=640:360",
                        "-c:a","copy",str(self.d/"repaired.mp4")],check=True)
        self.assertEqual(self.cli("probe","repaired.mp4")["frames"],96)
        for kind in ("paid_generation", "upload"):
            self.assertEqual(self.cli("reserve",kind,"scope.json")["action"],"reuse")


if __name__ == "__main__":
    unittest.main()
