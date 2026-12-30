"""Build the README preview from the archived Linux session, with no new timings."""
from pathlib import Path
import tempfile

from PIL import Image, ImageDraw
import pymupdf as fitz

from release.report import report

ROOT = Path(__file__).resolve().parents[1]


def preview():
    gap = 22
    width = 510
    height = 700
    pages = (0, 3, 11)
    canvas = Image.new("RGB", ((gap+width)*len(pages)+gap, height+2*gap), "#e7eef1")
    draw = ImageDraw.Draw(canvas)
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp)/"example.pdf"
        report(ROOT/"study"/"linux", pdf)
        with fitz.open(pdf) as doc:
            for col,index in enumerate(pages):
                pix = doc[index].get_pixmap(matrix=fitz.Matrix(2,2))
                page = Image.frombytes("RGB", (pix.width,pix.height), pix.samples)
                left = gap+col*(gap+width)
                draw.rectangle((left+3,gap+4,left+width+3,gap+height+4), fill="#cddae0")
                canvas.paste(page.resize((width,height),Image.Resampling.LANCZOS),(left,gap))
    target = ROOT/"docs"/"figures"/"report-preview.png"
    canvas.save(target,optimize=True)
    print(target)


if __name__ == "__main__":
    preview()
