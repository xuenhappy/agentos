"""Assemble only verified long-form chapters, with the same chapter and figure numbers as the complete draft."""
from pathlib import Path as P
from collections import defaultdict
import re,json
def read(s):return P(s).read_text()
def save(s,t):P(s).write_text(t)
def index():
    items=defaultdict(list)
    names={t[0]:t[1] for t in (r.split('\t') for r in read('notes/units.tsv').splitlines()[1:])}
    for row in read('notes/long-source.tsv').splitlines():
        k,span,ids,detail=row.split('\t')
        items[k].append((names[k],span,ids,detail))
    for p in sorted(P('notes/segments').glob('*.tsv')):
        for row in read(p).splitlines():
            if not row.strip():continue
            k,f,span,ids,detail=row.split('\t')
            assert k==p.stem,(k,p)
            items[k].append((f,span,ids,detail))
    return dict(sorted(items.items()))
def series(data):
    spans=[]
    for k in sorted(map(int,data)):
        if not spans or k!=spans[-1][-1]+1:spans.append([k])
        else:spans[-1].append(k)
    return '、'.join(f'{v[0]}–{v[-1]}' if len(v)>1 else str(v[0]) for v in spans)
def outline():
    info={}
    for l in read('includes.tex').splitlines():
        if l.startswith('\\part'):part=l[6:-1]
        elif l.startswith('\\volume'):vol=l
        elif l.startswith('\\input{chapters/'):info[l[-4:-1]]=(part,vol)
    return info
def assemble():
    src=read('includes.tex')
    pieces=re.split(r'^\\part\{(.+?)\}\n',src,flags=re.M)
    chapters=[]
    for n,title in enumerate(pieces[1::2],1):
        part=pieces[2*n]
        body=re.sub(r'\\input\{guides/p\d\}\n','',part)
        chapters.append(body.strip())
        name=('epistemology' if n==1 else 'part'+str(n))+'.tex'
        start=int(re.search(r'\\input\{chapters/(\d+)\}',body)[1])-1
        tag=['第一部分','第二部分','第三部分','第四部分'][n-1]+'　'+title
        save(name, '\n'.join([r'\input{style}',r'\hypersetup{pdftitle={智能动力学与 AgentOS · '+tag+'}}',r'\begin{document}',r'\paintedcover{'+tag+'}',r'\bookcontents',r'\mainmatter',r'\setcounter{chapter}{'+str(start)+'}',part.strip(),r'\end{document}','']))
    save('first.tex','\n'.join([r'\input{style}',r'\hypersetup{pdftitle={智能动力学与 AgentOS · 正文单册}}',r'\begin{document}',r'\mainmatter',*chapters,r'\end{document}','']))
if __name__=='__main__':assemble()
