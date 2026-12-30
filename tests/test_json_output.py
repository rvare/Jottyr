import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "src" / "main.py"


class JsonOutputTest(unittest.TestCase):
    def export(self, source, flag="-o"):
        with tempfile.TemporaryDirectory() as home:
            notes = Path(home) / "notes.txt"
            notes.write_text(source, encoding="utf-8")
            subprocess.run(
                [sys.executable, str(CLI), flag, "json"],
                env=dict(os.environ, HOME=home, USERPROFILE=home),
                check=True,
                capture_output=True,
            )
            self.assertEqual(notes.read_text(encoding="utf-8"), source)
            exports = list(Path(home).glob("*_notes.json"))
            self.assertEqual(len(exports), 1)
            return json.loads(exports[0].read_text(encoding="utf-8"))

    def test_preserves_order_importance_and_note_text(self):
        notes = self.export(
            '2026-03-01  café  "menu"\n'
            '(*) 2026-03-02T09:30  call back'
        )
        self.assertEqual(notes, [
            {"date": "2026-03-01", "important": False, "content": 'café  "menu"'},
            {"date": "2026-03-02T09:30", "important": True, "content": "call back"},
        ])

    def test_empty_file(self):
        self.assertEqual(self.export("", "--output"), [])
