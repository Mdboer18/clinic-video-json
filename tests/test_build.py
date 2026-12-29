"""Exercise the installed CLI in a media-free directory."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SkillTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.demo = json.loads((ROOT / "references/demo.json").read_text(encoding="utf-8"))

    def build(self, *args, ok=True):
        source = self.cwd / "draft.json"
        source.write_text(json.dumps(self.demo, ensure_ascii=False), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-IB", str(ROOT / "scripts/build.py"), "--standalone",
             str(source), *args], cwd=self.cwd, capture_output=True, encoding="utf-8"
        )
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result

    def test_example_and_roundtrip(self):
        self.build("--trace", "--seconds", "16", "--output", "one.json")
        self.demo = json.loads((self.cwd / "one.json").read_text(encoding="utf-8"))
        self.assertEqual(len(self.demo["scenes"]), 2)
        self.assertEqual(len(self.demo["labels"]), 12)
        self.assertEqual(len({s["id"] for s in self.demo["scenes"]}), 2)
        self.build("--output", "two.json")
        self.assertEqual(self.demo, json.loads((self.cwd / "two.json").read_text(encoding="utf-8")))

    def test_guards(self):
        self.build("--seconds", "300", ok=False)
        self.build("--publish", ok=False)
        original = self.cwd / "old.json"
        original.write_text("old", encoding="utf-8")
        self.build("--output", str(original), ok=False)
        self.assertEqual(original.read_text(encoding="utf-8"), "old")

    def test_invalid_scene_never_writes(self):
        for edit in ({"duration": 85}, {"duration": 3.1}, {"face": "missing"},
                     {"slot": 12}, {"url": "https://example.org"}, {"quote": ""}):
            with self.subTest(edit=edit):
                s = self.demo["scenes"][0]
                self.demo["scenes"][0] = {**s, **edit}
                self.build("--output", "invalid.json", ok=False)
                self.assertFalse((self.cwd / "invalid.json").exists())
                self.demo["scenes"][0] = s


if __name__ == "__main__":
    unittest.main()
