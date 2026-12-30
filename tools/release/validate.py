"""Verify the release reports against the original, independently audited sessions."""
from pathlib import Path
import tempfile
import shutil

import pymupdf as fitz
from pypdf import PdfReader

from report import report

ROOT = Path(__file__).resolve().parents[2]


def inspect(path):
    reader = PdfReader(path, strict=True)
    assert len(reader.pages) == 21
    with fitz.open(path) as doc:
        assert not doc.is_repaired
        assert len(doc[3].get_images()) == 6
        for page in doc:
            pix = page.get_pixmap()
            assert not pix.is_unicolor
            for block in page.get_text("dict", flags=0)["blocks"]:
                for line in block.get("lines", []):
                    for s in line["spans"]:
                        rect = fitz.Rect(s["bbox"])
                        assert rect in page.rect, (page.number, rect, s["text"])
                        assert rect.x1 < 593 and rect.x0 > 15, (page.number, rect, s["text"])
        body = "".join(p.get_text() for p in list(doc)[4:])
        assert all(body.count(x) == 34 for x in ["JavaScript", "Python", "Rust", "C++"])
        assert all(("W%02d" % k) in body for k in range(1, 32))
        assert all(("S%02d" % k) in body for k in range(1, 4))
    print("Verified PDF, 21 pages, 6 images and all program tables:", path.name)


def fixtures():
    (ROOT/"dist").mkdir(exist_ok=True)
    for host, signature in (("linux","1.100"), ("win","1.012")):
        dest = ROOT/"dist"/(host+"-example.pdf")
        study = ROOT/"study"/host
        report(study, dest)
        inspect(dest)
        assert signature in PdfReader(dest).pages[0].extract_text()
        with tempfile.TemporaryDirectory() as tmp:
            incomplete = Path(tmp)
            (incomplete/"data").mkdir()
            for csv in ("summary", "workloads", "ratios"):
                shutil.copy(study/"data"/(csv+".csv"), incomplete/"data")
            (incomplete/"data"/"runs.jsonl").write_text("")
            try:
                report(incomplete, incomplete/"invalid.pdf")
            except ValueError as error:
                assert "launches" in str(error)
            else:
                raise AssertionError("Published an incomplete session")
            assert not (incomplete/"invalid.pdf").exists()


if __name__ == "__main__":
    fixtures()
