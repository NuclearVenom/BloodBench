"""Link the BloodBench repository, author ORCID and preprint DOI.

Run after study/package.py. All original objects including the attached study
are retained. Existing signed or unrelated documents are not supported.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import io
import shutil
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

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
ORCID = '0009-0002-3733-9545'
DOI = '10.5281/zenodo.25756460'
AUTHOR_URL = 'https://orcid.org/' + ORCID
PAPER_URL = 'https://doi.org/' + DOI
AREA = fitz.Rect(292, 121, 563, 151)


def make_room(page):
    """Move the abstract and its top rule down one line in the archived layout."""
    doc = page.parent
    xref, = page.get_contents()
    data = doc.xref_stream(xref)
    start = data.index(b'n 40 684.8898 m 555.2756 684.8898 l S')
    end = data.index(b'n 40 528.8898 m 555.2756 528.8898 l S')
    if b'(ABSTRACT)' not in data[start:end]:
        raise ValueError('Unexpected abstract layout')
    doc.update_stream(xref, data[:start] + b'q\n1 0 0 1 0 -19 cm\n'
                      + data[start:end] + b'Q\n' + data[end:])


def metadata(doc):
    """Expose the identifiers in both the PDF Info dictionary and XMP."""
    info = doc.metadata
    ref = int(doc.xref_get_key(-1, 'Info')[1].split()[0])
    now = datetime.now(timezone.utc)
    created = datetime.strptime(info['creationDate'][2:16], '%Y%m%d%H%M%S')
    for key, value in [('DOI', DOI), ('AuthorORCID', AUTHOR_URL),
                       ('ModDate', now.strftime("D:%Y%m%d%H%M%S+00'00'"))]:
        doc.xref_set_key(ref, key, fitz.get_pdf_str(value))
    doc.set_xml_metadata(f'''<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
 <rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:prism="http://prismstandard.org/namespaces/basic/2.0/"
  xmlns:pdfx="http://ns.adobe.com/pdfx/1.3/" xmlns:xmp="http://ns.adobe.com/xap/1.0/"
  xmlns:pdf="http://ns.adobe.com/pdf/1.3/">
 <dc:title><rdf:Alt><rdf:li xml:lang="x-default">{escape(info['title'])}</rdf:li></rdf:Alt></dc:title>
 <dc:creator><rdf:Seq><rdf:li>{escape(info['author'])}</rdf:li></rdf:Seq></dc:creator>
 <dc:description><rdf:Alt><rdf:li xml:lang="x-default">{escape(info['subject'])}</rdf:li></rdf:Alt></dc:description>
 <dc:format>application/pdf</dc:format>
 <dc:identifier>doi:{DOI}</dc:identifier>
 <prism:doi>{DOI}</prism:doi>
 <prism:url>{PAPER_URL}</prism:url>
 <pdfx:DOI>{DOI}</pdfx:DOI>
 <pdfx:AuthorORCID>{AUTHOR_URL}</pdfx:AuthorORCID>
 <pdf:Keywords>{escape(info['keywords'])}</pdf:Keywords>
 <pdf:Producer>{escape(info['producer'])}</pdf:Producer>
 <xmp:CreatorTool>{escape(info['creator'])}</xmp:CreatorTool>
 <xmp:CreateDate>{created:%Y-%m-%dT%H:%M:%SZ}</xmp:CreateDate>
 <xmp:ModifyDate>{now:%Y-%m-%dT%H:%M:%SZ}</xmp:ModifyDate>
 </rdf:Description></rdf:RDF></x:xmpmeta>
<?xpacket end="w"?>''')


def overlay(page):
    """Place the vector Octicon and selectable, linked byline text."""
    make_room(page)
    width, height = page.rect.width, page.rect.height
    right = width - 40
    name = 'BloodBenchLink'
    pdfmetrics.registerFont(TTFont(name, FONT))
    pdfmetrics.registerFont(TTFont('BylineBold', FONT.replace('Semibold', 'Bold')))
    pts = 10.3
    x = right - pdfmetrics.stringWidth(LABEL, name, pts)
    buf = io.BytesIO()
    canvas = Canvas(buf, pagesize=(width, height), initialFontName=name,
                    initialFontSize=pts, invariant=True)
    canvas.setFillColor(HexColor('#006B63'))
    canvas.drawString(x, height - 143, LABEL)
    identifiers = []
    for label, value, uri in [('ORCID', ORCID, AUTHOR_URL), ('DOI', PAPER_URL, PAPER_URL)]:
        offset = pdfmetrics.stringWidth(label, 'BylineBold', 8.8) + 7.4
        length = offset + pdfmetrics.stringWidth(value, name, 9.9)
        left = 40 if label == 'ORCID' else right - length
        canvas.setFillColor(HexColor('#435D6C'))
        canvas.setFont('BylineBold', 8.8)
        canvas.drawString(left, height - 162, label)
        canvas.setFillColor(HexColor('#006B63'))
        canvas.setFont(name, 9.9)
        canvas.drawString(left + offset, height - 162, value)
        identifiers.append((fitz.Rect(left-1.8, 151.5, left+length+1.8, 166.8), uri))
    canvas.save()
    with fitz.open(stream=buf.getvalue(), filetype='pdf') as layer:
        page.show_pdf_page(page.rect, layer, 0)
    icon = ROOT / 'docs/assets/mark-github-16.svg'
    with fitz.open(icon) as svg, fitz.open(stream=svg.convert_to_pdf(), filetype='pdf') as logo:
        page.show_pdf_page(fitz.Rect(x-23, 130.5, x-6, 147.5), logo, 0)
    box = fitz.Rect(x-26, 128, right+2, 150)
    assert AREA.contains(box)
    page.insert_link({'kind': fitz.LINK_URI, 'from': box, 'uri': URL})
    for box, uri in identifiers:
        page.insert_link({'kind': fitz.LINK_URI, 'from': box, 'uri': uri})


def verify(before, after):
    with fitz.open(before) as src, fitz.open(after) as dst:
        assert len(src) == len(dst) == 58
        assert src.get_toc() == dst.get_toc()
        assert all(dst.metadata[k] == v for k, v in src.metadata.items() if k != 'modDate')
        assert all(uri in dst.get_xml_metadata() for uri in (AUTHOR_URL, PAPER_URL))
        assert src.embfile_names() == dst.embfile_names() == ['blood-two-host.zip']
        assert src.embfile_get(0) == dst.embfile_get(0)
        for i, (a, b) in enumerate(zip(src, dst)):
            original, updated = a.get_links(), b.get_links()
            if i == 0:
                added = [LABEL, 'ORCID', ORCID, 'DOI', PAPER_URL]
                assert Counter(b.get_text().split()) == Counter(a.get_text().split() + added)
                assert updated[:-3] == original
                assert [link['uri'] for link in updated[-3:]] == [URL, AUTHOR_URL, PAPER_URL]
                for link in updated[-3:]:
                    assert link['uri'].split('/')[-1] in b.get_textbox(link['from'])
                    assert not any(link['from'].intersects(other['from'])
                                   for other in updated if other != link)
                for p in (a, b):
                    p.draw_rect(AREA, color=None, fill=(1,1,1), overlay=True)
                    p.draw_rect((37, 151, 559, 300), color=None, fill=(1,1,1), overlay=True)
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
            metadata(doc)
            doc.saveIncr()
        verify(args.source, temp)
        temp.replace(args.output)


if __name__ == '__main__':
    main()
