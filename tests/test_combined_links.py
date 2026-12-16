"""Combined prefaces need the same fragments as headings rendered by GitHub."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
import unittest


ROOT = Path(__file__).resolve().parents[1] / "prefaces"
LOCALES = {"en": "Page", "ru": "Страница"}


class CombinedLinksTest(unittest.TestCase):
    def check_links(self, combined, lang):
        prefix = LOCALES[lang]
        markdown = combined.read_text(encoding="utf-8")
        links = re.findall(rf"(?m)^- \[({prefix} \d\d [^\]]+)\]\(#([^\n)]+)\)$", markdown)
        headings = re.findall(rf"(?m)^## ({prefix} \d\d .+)$", markdown)
        self.assertEqual(len(links), 7)
        self.assertEqual([title for title, _ in links], headings)
        # GitHub removes the punctuation (including the em dash) but replaces
        # each space independently, so both spaces around the dash remain.
        for title, target in links:
            cleaned = re.sub(r"[^\w -]", "", title).lower().replace(" ", "-")
            self.assertEqual(target, cleaned)
        first = f"{prefix.lower()}-01--mādhavanidāna-title-page-vol-1"
        self.assertEqual(links[0][1], first)

    def test_committed_english_and_russian_toc(self):
        for lang in LOCALES:
            with self.subTest(lang=lang):
                self.check_links(ROOT / f"snppref_all.{lang}.md", lang)

    @contextmanager
    def generated(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            script = folder / "build_combined.py"
            shutil.copyfile(ROOT / script.name, script)
            for source in ROOT.glob("snppref[0-9][0-9]*.md"):
                shutil.copyfile(source, folder / source.name)
            subprocess.run(
                [sys.executable, str(script)], check=True, capture_output=True,
                env={**os.environ, "DICT": "snp"}, timeout=20,
            )
            yield folder

    def test_generated_english_and_russian_toc(self):
        with self.generated() as folder:
            for lang in LOCALES:
                with self.subTest(lang=lang):
                    self.check_links(folder / f"snppref_all.{lang}.md", lang)

    def test_generated_scan_metadata_is_not_lost_after_date_line(self):
        with self.generated() as folder:
            for lang, prefix in LOCALES.items():
                with self.subTest(lang=lang):
                    markdown = (folder / f"snppref_all.{lang}.md").read_text(encoding="utf-8")
                    self.assertIn(f"## {prefix} 01 — Mādhavanidāna Title Page (vol. 1)", markdown)
                    self.assertEqual(len(re.findall(r"<sub>[^\n]*\(https://[^\n)]+\)</sub>", markdown)), 7)
                    self.assertNotIn("source_scan:", markdown)


if __name__ == "__main__":
    unittest.main()
