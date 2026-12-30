"""Verify the release reports against the original, independently audited sessions."""
import csv
import json
import math
from pathlib import Path
import tempfile
import shutil

import pymupdf as fitz
from pypdf import PdfReader

from report import report

ROOT = Path(__file__).resolve().parents[2]
EXPECTED_LINKS = {
    "https://github.com/NuclearVenom/BloodBench": "github.com/NuclearVenom/BloodBench",
    "https://orcid.org/0009-0002-3733-9545": "0009-0002-3733-9545",
    "https://doi.org/10.5281/zenodo.25756460": "10.5281/zenodo.25756460",
}


def check_footer(page, pdf_page):
    footer = fitz.Rect(30, 792, 582, 829)
    assert page.get_textbox(footer).count("Ranasurya Ghosh") == 1, page.number
    links = page.get_links()
    assert len(links) == 3 and {l["uri"] for l in links} == set(EXPECTED_LINKS)
    for link in links:
        box = link["from"]
        assert link["kind"] == fitz.LINK_URI and box in footer
        assert EXPECTED_LINKS[link["uri"]] in page.get_textbox(box)
        assert not any(box.intersects(other["from"]) for other in links if link != other)
    # Check the embedded annotations independently of viewer URL detection.
    annotations = [a.get_object() for a in pdf_page["/Annots"]]
    assert all(a["/Subtype"] == "/Link" and a["/A"]["/S"] == "/URI" for a in annotations)
    assert {a["/A"]["/URI"] for a in annotations} == set(EXPECTED_LINKS)


def inspect(path):
    reader = PdfReader(path, strict=True)
    data = Path(path).parent/"data"
    custom = False
    if (data/"suite.json").is_file():
        plan = json.loads((data/"suite.json").read_text())
        custom = plan["profile"]=="custom"
        with (data/"workloads.csv").open(encoding="utf-8",newline="") as f:
            rows = list(csv.DictReader(f))
        main = [r for r in rows if r["id"].startswith("W")]
        controls = len(rows)-len(main)
        families = len({r["family"] for r in main})
        count = len(rows)
        images = len(plan["renders"])+len(plan["screens"])
        start = 2 + max(1,math.ceil(controls/3)) + math.ceil(families/10)
    else:
        count, images, start = 34, 6, 4
    n = start + math.ceil(count/2)
    assert len(reader.pages) == n
    with fitz.open(path) as doc:
        assert not doc.is_repaired
        assert len(doc[start-1].get_images()) == images
        assert f"{count*66:,} timed launches" in doc[0].get_text()
        for page in doc:
            check_footer(page, reader.pages[page.number])
            assert ("CUSTOM RUN" in page.get_text()) == custom
            pix = page.get_pixmap()
            assert not pix.is_unicolor
            for block in page.get_text("dict", flags=0)["blocks"]:
                for line in block.get("lines", []):
                    for s in line["spans"]:
                        rect = fitz.Rect(s["bbox"])
                        assert rect in page.rect, (page.number, rect, s["text"])
                        assert rect.x1 < 593 and rect.x0 > 15, (page.number, rect, s["text"])
        body = "".join(p.get_text() for p in list(doc)[start:])
        if custom:
            for r in rows:
                assert r["name"] in body and r["key"] in body
            assert plan["sha256"][:12] in doc[0].get_text()
        else:
            assert n==21 and count==34 and images==6
            assert all(("W%02d" % k) in body for k in range(1,32))
            assert all(("S%02d" % k) in body for k in range(1,4))
        for p in list(doc)[start:]:
            for column in ("JavaScript","Python","Rust","C++"):
                assert column in p.get_text()
    print(f"Verified {n} author credits, {3*n} links, {images} images and {count} task tables:",path.name)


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
