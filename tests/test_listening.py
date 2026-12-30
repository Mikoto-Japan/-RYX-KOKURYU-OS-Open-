"""Public release checks. Generate disposable synthetic PCM only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]


class Listening(unittest.TestCase):
    def test_music_resources(self):
        doc = (ROOT / "RYX-KOKURYU-OS.md").read_text(encoding="utf-8")
        files = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))["sha256"]
        for name in ("listen-to-lyrics", "song-style"):
            self.assertIn(f"](#reference-{name})", doc)
        for name in ("listening_map", "probe_audio"):
            self.assertIn(f"scripts/{name}.py", files)
        for term in ("RYX MUSIC 3.5", "性別で固定しない", "短く単純明快", "原曲・リマスター・リミックス"):
            self.assertIn(term, doc)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg tools")
    def test_gap_and_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample 1.wav"
            with wave.open(str(path), "wb") as f:
                f.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                sound = bytes([0, 64, 0, 192]) * 8000
                gap = bytes(8000)
                f.writeframes(gap + sound + gap + sound + gap)

            def run(name):
                return json.loads(subprocess.check_output(
                    [sys.executable, str(ROOT / "scripts" / name), str(path)], text=True))

            meta = run("probe_audio.py")
            self.assertTrue(meta["ok"])
            self.assertAlmostEqual(meta["duration_seconds"], 5.5, places=2)
            windows = run("listening_map.py")["candidate_windows"]
            self.assertEqual(len(windows), 2)
            self.assertAlmostEqual(windows[0]["to_s"], 2.75, places=2)
            self.assertEqual(windows[0]["to_s"], windows[1]["from_s"])
            for w in windows:
                for start in w["listen_from_s"]:
                    self.assertGreaterEqual(start, w["from_s"])
                    self.assertLessEqual(start + w["excerpt_s"], w["to_s"] + 0.01)
