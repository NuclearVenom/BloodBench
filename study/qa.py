import fitz,sys,collections,re
from pathlib import Path
doc=fitz.open(sys.argv[1] if len(sys.argv)>1 else 'manuscript.pdf')
assert len(doc)==len(doc.get_toc())==58
links=0
for i,p in enumerate(doc):
    words=p.get_text('words');tx=p.get_text()
    assert all(c not in tx for c in ('\x00','\ufffd','□','■')),(i,tx)
    assert all(w[0]>27 and w[2]<568 and w[1]>10 and w[3]<830 for w in words),i
    if i>=24:assert all(tx.count(l)>=2 for l in ['Blood','Rust','Python','JS','C++'])
    for link in p.get_links():
        if link['kind']==1:assert 0<=link['page']<58;links+=1
        elif link['kind']==4:assert 1<=int(link['page'])<=58;links+=1
        else:assert link['kind']==2
    if i==8:assert [int(a['page']) for a in p.get_links()]==list(range(25,56))
    for j,a in enumerate(words):
        for b in words[j+1:]:
            if abs(a[1]-b[1])>11 or abs(a[0]-b[0])>285:continue
            box=fitz.Rect(*a[:4])&fitz.Rect(*b[:4])
            if box.get_area()>min((a[2]-a[0])*(a[3]-a[1]),(b[2]-b[0])*(b[3]-b[1]))*.24: print('overlap',i+1,a[4],b[4])
assert links==165,links
print('checked',len(doc),'pages and',links,'internal links')
print('images',[(p.number+1,len(p.get_images())) for p in doc if p.get_images()])
print('archive',doc.embfile_names())
assert sum(a['kind']==2 for p in doc for a in p.get_links())==14
assert doc.metadata['author']=='Ranasurya Ghosh'
assert [len(doc[i].get_images()) for i in [1,12,13]]==[8,3,3]
import csv
with open('case_intervals.csv', encoding='utf8') as fd:
    rows=list(csv.DictReader(fd))
    assert len(rows)==136
    for j,r in enumerate(rows):
        txt=doc[24+(j//2)%34].get_text()
        values=[float(r[k]) for k in ['blood_over_c','low_95','high_95']]
        assert r['id'] in txt and '{:.3f} [{:.3f}, {:.3f}]'.format(*values) in txt
print('Checked all appendix interval labels against case_intervals.csv')
