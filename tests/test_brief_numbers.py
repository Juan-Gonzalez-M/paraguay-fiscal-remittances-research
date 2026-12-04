"""Research Brief: paper/numbers.tex is regenerated identically from the CSVs and every macro used is defined."""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = re.compile(r"^(N[A-Z]|First|Last|Max|Spain|US|Arg|Other|TopThree|Jump|Rmse|Roll|Eval|Loss|Boot)")


class BriefNumbers(unittest.TestCase):
    def test_numbers_regenerated_identically(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "paper"
            shutil.copytree(ROOT / "paper", p, ignore=shutil.ignore_patterns("figures", "*.pdf"))
            for sub in ("data", "results"):
                (Path(d) / sub).symlink_to(ROOT / sub)
            subprocess.run([sys.executable, str(p / "make_numbers.py")], check=True, capture_output=True)
            self.assertEqual((p / "numbers.tex").read_bytes(), (ROOT / "paper/numbers.tex").read_bytes())

    def test_macros_defined(self):
        defined = set(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", (ROOT / "paper/numbers.tex").read_text()))
        for f in ("paper/note.tex", "slides/slides.tex"):
            used = set(re.findall(r"\\([A-Za-z]+)", (ROOT / f).read_text()))
            missing = sorted(u for u in used if PREFIX.match(u) and u not in defined)
            self.assertEqual(missing, [], f)

    def test_pdfs_exist(self):
        for f in ("paper/note.pdf", "slides/slides.pdf"):
            self.assertTrue((ROOT / f).is_file(), f)


if __name__ == "__main__":
    unittest.main()
