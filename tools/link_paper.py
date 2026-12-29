"""Add the BloodBench repository link to the byline of the archived paper.

Run after study/package.py. All original objects including the attached study
are retained. Existing signed or unrelated documents are not supported.
"""
import argparse
import io
import shutil
import tempfile
from pathlib import Path

import fitz
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[1]
PAPER = 'Blood-0.0.25-Ranasurya-Ghosh.pdf'
URL = 'https://github.com/NuclearVenom/BloodBench'
LABEL = URL.removeprefix('https://')
FONT = '/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf'
AREA = fitz.Rect(292, 121, 563, 154)


def overlay(page):
    """Place a vector Octicon and selectable text under one link annotation."""
    width, height = page.rect.width, page.rect.height
    right = width - 40
    name = 'BloodBenchLink'
    pdfmetrics.registerFont(TTFont(name, FONT))
    pts = 10.3
    x = right - pdfmetrics.stringWidth(LABEL, name, pts)
    buf = io.BytesIO()
    canvas = Canvas(buf, pagesize=(width, height), initialFontName=name,
                    initialFontSize=pts, invariant=True)
    canvas.setFillColor(HexColor('#006B63'))
    canvas.drawString(x, height - 143, LABEL)
    canvas.save()
    with fitz.open(stream=buf.getvalue(), filetype='pdf') as layer:
        page.show_pdf_page(page.rect, layer, 0)
    icon = ROOT / 'docs/assets/mark-github-16.svg'
    with fitz.open(icon) as svg, fitz.open(stream=svg.convert_to_pdf(), filetype='pdf') as logo:
        page.show_pdf_page(fitz.Rect(x-23, 130.5, x-6, 147.5), logo, 0)
    box = fitz.Rect(x-26, 128, right+2, 150)
    assert AREA.contains(box)
    page.insert_link({'kind': fitz.LINK_URI, 'from': box, 'uri': URL})


def verify(before, after):
    with fitz.open(before) as src, fitz.open(after) as dst:
        assert len(src) == len(dst) == 58
        assert src.get_toc() == dst.get_toc() and src.metadata == dst.metadata
        assert src.embfile_names() == dst.embfile_names() == ['blood-two-host.zip']
        assert src.embfile_get(0) == dst.embfile_get(0)
        for i, (a, b) in enumerate(zip(src, dst)):
            original, updated = a.get_links(), b.get_links()
            if i == 0:
                assert LABEL in b.get_text()
                assert len(updated) == len(original) + 1
                assert updated[-1]['uri'] == URL and updated[:-1] == original
                assert a.get_pixmap().digest != b.get_pixmap().digest
                for p in (a,b):
                    p.draw_rect(AREA, color=None, fill=(1,1,1), overlay=True)
            else:
                assert original == updated
            assert a.get_pixmap().digest == b.get_pixmap().digest, i+1
    print('Verified the linked byline, original pages, metadata, bookmarks and archive.')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source', nargs='?', type=Path, default=ROOT/'study'/PAPER)
    ap.add_argument('output', nargs='?', type=Path, default=ROOT/'paper'/PAPER)
    args = ap.parse_args()
    if args.output.resolve() == args.source.resolve():
        ap.error('Use a distinct output path.')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as work:
        temp = Path(work)/PAPER
        shutil.copyfile(args.source, temp)
        with fitz.open(temp) as doc:
            if len(doc) != 58 or 'An Empirical Evaluation of Blood 0.0.25' != doc.metadata.get('title'):
                raise ValueError('Unexpected manuscript')
            if LABEL in doc[0].get_text():
                raise ValueError('The link already exists')
            overlay(doc[0])
            doc.saveIncr()
        verify(args.source, temp)
        temp.replace(args.output)


if __name__ == '__main__':
    main()
