"""Regression checks for the Open Edition after scripts/build.py."""
import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Distribution(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
        self.doc = (ROOT / 'RYX-KOKURYU-OS.md').read_text(encoding='utf-8')

    def test_versions(self):
        self.assertEqual(self.m['source_base'], 'R3.2')
        self.assertEqual(len(set(self.m['skills'])), 9)
        self.assertEqual(self.m['entrypoint'], 'skills/ryx-os/SKILL.md')
        for skill in self.m['skills']:
            path = ROOT / 'skills' / skill / 'SKILL.md'
            header = path.read_text(encoding='utf-8').split('---\n')[1]
            self.assertIn('version: "' + self.m['version'] + '"', header)
            self.assertIn('name: ' + skill + '\n', header)
        self.assertIn('version: ' + self.m['version'] + '\n', self.doc)

    def test_files(self):
        for path, digest in self.m['sha256'].items():
            data = (ROOT / path).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest, path)
        for p in (ROOT / 'skills').rglob('*.md'):
            self.assertIn(p.relative_to(ROOT).as_posix(), self.m['sha256'])

    def test_workflows(self):
        for term in ('TENSEI REVIEW', 'MUSIC DNA', 'CatAI', 'VISUAL IDENTITY',
                     'WORLD TO SONG 2.0', 'Suno → Mureka → ACE Music', '基本7頭'):
            self.assertIn(term, self.doc)
        self.assertIn('](#reference-world-to-song)', self.doc)
        self.assertEqual(len(re.findall(r'^\| WORLD [A-Z]+ \|', self.doc, re.M)), 8)
        self.assertNotIn('単発新曲はSunoのみ', self.doc)
        self.assertNotIn('基本5頭', self.doc)
