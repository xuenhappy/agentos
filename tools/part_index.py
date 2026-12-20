"""Cross-check full text, four offprints and collected edition; output printed folios."""
from pathlib import Path as P
from edition import read,outline
import re

SUPPLEMENT='49A'
SUPPLEMENT_FILE='depth/fwlt49a.tex'

def display(k):
    return k.lstrip('0')

def chapter_file(k):
    return SUPPLEMENT_FILE if k==SUPPLEMENT else 'chapters/'+k+'.tex'

def chapter_keys():
    keys=list(outline())
    keys.insert(keys.index('050'),SUPPLEMENT)
    return keys

def records(stem):
    aux=read('build/'+stem+'.aux')
    arr=re.findall(r'\\newlabel\{(ch:\d+|fw:chapter)\}\{\{(\d+[A-Z]?)\}\{(\d+)\}',aux)
    chapters={}
    for label,ch,pg in arr:
        k=SUPPLEMENT if label=='fw:chapter' else label[3:]
        assert display(k)==ch and k not in chapters,(label,ch)
        chapters[k]=int(pg)
    if stem in ('main','first','part2'):
        assert SUPPLEMENT in chapters,stem
    figures=re.findall(r'\\contentsline \{figure\}\{\\numberline \{(\d+[A-Z]?\.\d+)\}',aux)
    return chapters,figures

def run():
    info=outline()
    info[SUPPLEMENT]=info['049']
    m,master_figs=records('main')
    b,figs=records('first')
    assert list(m)==list(b)==chapter_keys()
    assert master_figs==figs
    o=['# 四册与合订本的正文起页','',
       '表内按印在页面下方的页码定位。分册各自从第一页起排，章号和图号沿用合订本。第 49A 章接在第 49 章之后，原有章号保持不变。','',
       '| 部分 | 章 | 章名 | 分册页 | 正文单册页 | 合订本页 |','|---|---:|---|---:|---:|---:|']
    allfigs=[];chs=[]
    for part in ['epistemology','part2','part3','part4']:
        c,f=records(part)
        allfigs+=f
        chs+=list(c)
        for k in c:
            name=re.search(r'\\chapter\{(.+?)\}',read(chapter_file(k)))[1]
            o.append(f'| {info[k][0]} | {display(k)} | {name} | {c[k]} | {b[k]} | {m[k]} |')
    assert chs==list(m)
    assert allfigs==figs
    P('notes/parts.md').write_text('\n'.join(o)+'\n')
    print(len(chs),len(allfigs))
if __name__=='__main__':run()
