"""Render the methods equations with pdfLaTeX and embed the vector pages."""
from pathlib import Path
import tempfile, subprocess, fitz
formulae=[
(5,495,46,390,r"R_{A/B}=\exp\!\left[\frac{1}{31}\sum_{i=1}^{31}\ln\!\left(\frac{\operatorname{median}_{b}\,t_{i,A,b}}{\operatorname{median}_{b}\,t_{i,B,b}}\right)\right]"),
(12,144,29,300,r"S_4=\frac{\operatorname{median}_{b}\,t_{\mathrm{serial},b}}{\operatorname{median}_{b}\,t_{\mathrm{parallel},b}}"),
(17,159,36,380,r"U=100\,\frac{\sum_{r} (t_{\mathrm{user},r}+t_{\mathrm{kernel},r})}{\sum_{r}t_{\mathrm{wall},r}}\;\%")]
def insert_equations(source,target):
    template=r"""\documentclass[12pt,border=1pt]{standalone}
\usepackage{amsmath,lmodern,xcolor}
\definecolor{ink}{HTML}{142B3B}
\begin{document}\color{ink}$\displaystyle INSERTFORMULA$\end{document}"""
    with tempfile.TemporaryDirectory() as td,fitz.open(source) as doc:
        for i,(pg,y,h,w,formula) in enumerate(formulae+[(15,490.8,12.25,90,r"3.0125 \times 10^{-29}")]):
            name=f'eq{i}'
            src=Path(td)/(name+'.tex')
            src.write_text(template.replace('INSERTFORMULA',formula))
            result=subprocess.run(['pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode',src.name],cwd=td,stdout=subprocess.PIPE,text=True)
            if result.returncode:raise RuntimeError(result.stdout[-1000:])
            with fitz.open(src.with_suffix('.pdf')) as eq:
                page=doc[pg-1]
                mid=page.rect.width/2
                if pg==15:
                    end=page.rect.width-44.4
                    w=h*eq[0].rect.width/eq[0].rect.height
                    mid=end-w/2
                page.show_pdf_page(fitz.Rect(mid-w/2,y,mid+w/2,y+h),eq,0,keep_proportion=True)
        doc.save(target,garbage=4,deflate=True)
