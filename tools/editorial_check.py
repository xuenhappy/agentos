"""Check the typeset text and arrow space as well as the manuscript sources."""
from pathlib import Path as P
import hashlib,json,re,subprocess,sys
import xml.etree.ElementTree as ET
from arrowspace import bounds,pairs,gap
from part_index import records,chapter_keys,display,chapter_file
def read(s):return P(s).read_text()
data=P('elegantbook.cls').read_bytes()
assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='ad8bb9ce1d0669c8846cc90708901b823aedb72e'
assert ']{elegantbook}' in read('style.tex')
assert r'\setcounter{tocdepth}{0}' in read('style.tex')
assert 'bookmarksdepth=chapter' in read('style.tex')
intros=json.loads(read('notes/introductions.json'))
rendered=re.findall(r'^\\volume\{第 (\d+) 篇[^}]*\}\{(.+)\}$',read('includes.tex'),re.M)
assert len(rendered)==28 and dict(rendered)==intros
sizes=[len(re.findall('[一-龥]',s)) for s in intros.values()]
assert min(sizes)>=160
chapters=[*P('chapters').glob('*.tex')]
book='\n'.join(read(p) for p in chapters)
assert (len(chapters),book.count('\\section{'),book.count('\\subsection{'))==(188,382,2386)
terms=r'\.py(?![a-z])|python|随书|随稿|实跑|运行脚本|(?<!可)执行脚本|配套程序'
for p in [*chapters,*[p for d in ['guides','depth','legacy','appendix'] for p in P(d).glob('*.tex')],
          'style.tex','includes.tex','cards.tex','main.tex','preface.tex','front-map.tex','concordance.tex','sources.tex']:
    assert not re.search(terms,read(p),re.I),p
assert all(name in read('preface.tex') for name in ['第一张地图','第二张地图','致读者',r'\input{front-map}'])
print('ElegantBook verified. 28 introductions, Han characters:',sum(sizes),'range:',min(sizes),max(sizes))
if '--figures' in sys.argv:
    graphs=json.loads(read('notes/graphs.json'))
    distances=[]
    for name,chains in graphs.items():
        root=ET.parse('build/'+name+'.svg')
        nodes=bounds(root)
        edges=set()
        for edge in root.findall('.//{*}g[@class="edge"]'):
            assert edge.find('{*}polyline') is None
            u,v=edge.find('{*}title').text.split('->')
            edges.add((u,v))
            poly=pairs(edge.find('{*}polygon').get('points'))
            distances.append(min(gap(nodes[v],p) for p in poly))
        assert edges=={(u,v) for chain in chains.split(';') for a in [chain.split('>')] for u,v in zip(a,a[1:])}
    print(len(graphs),'diagrams,',len(distances),'arrows. Minimum gap at SVG size:',round(min(distances),3),'pt.')
    assert len(graphs)==234 and min(distances)>=2.80
if '--print' in sys.argv:
    doc='build/AgentOS.pdf'
    pages=int(re.search(r'Pages:\s*(\d+)',subprocess.check_output(['pdfinfo',doc],text=True))[1])
    assert pages>=2522
    text=subprocess.check_output(['pdftotext',doc,'-'],text=True)
    assert not re.search(terms,re.sub(r'\s+','',text),re.I)
    print('Print text check passed on',pages,'pages.')
    starts,_=records('main')
    assert list(starts)==chapter_keys()
    source=read('notes/editorial-outline.md')
    goals=dict(re.findall(r'^#### 第 (\w+) 章　.+?\n\n\*\*章目标\*\*　(.+?)　\*\*来源\*\*',source,re.M))
    assert list(goals)==list(starts)
    header=source.split('## 先看篇章总目录',1)[1].split('\n---\n',1)[0]
    rows=['# 《智能动力学与 AgentOS》篇首语与全书目录','',
          f'**四部分 · {len(intros)} 篇 · {len(starts)} 章**　｜　ElegantBook 2.3　｜　2026 年 12 月 21 日','',
          '页码以合订本的正文页脚为准。第 49A 章补入第二部分第 10 篇，第 50 章及后续章号沿用原编号。']
    seen=[]; parts=0; volumes=0
    for line in header.splitlines():
        if line.startswith('### 第') and '部分　' in line:
            rows+=['',line[1:]]
            parts+=1
        elif match:=re.fullmatch(r'\*\*(第 (\d+) 篇　.+?)\*\*　(.+)',line):
            name,vol,goal=match.groups()
            rows+=['','### '+name,'',goal,'',intros[vol],'',
                   '| 章 | 章名 | 本章目标 | 起页 |','|---|---|---|---:|']
            volumes+=1
        elif match:=re.fullmatch(r'- (\w+)　(.+)',line):
            k=match[1]
            title=re.search(r'\\chapter\{(.+?)\}',read(chapter_file(k)))[1]
            rows.append(f'| {display(k)} | {title} | {goals[k]} | {starts[k]} |')
            seen.append(k)
        elif line.strip() and parts:
            rows+=['',line]
    assert seen==list(starts) and parts==4 and volumes==len(intros)
    P('notes/reading.md').write_text('\n'.join(rows)+'\n')
    P('outline.md').write_text(P('notes/reading.md').read_text())
