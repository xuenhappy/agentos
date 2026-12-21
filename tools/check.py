"""Validate the manuscript separately from the publication gate. Python 3.10+."""
import collections as c, pathlib as p, re, json, hashlib,sys,subprocess
P=p.Path
def read(s):return P(s).read_text(encoding='utf-8')
from part_index import SUPPLEMENT,SUPPLEMENT_FILE,chapter_keys,records
src=read('includes.tex')
supplement=read(SUPPLEMENT_FILE)
for path in ['includes.tex','part2.tex','first.tex']:
    edition=read(path)
    hook=r'\input{depth/fwlt49a}'
    assert edition.count(hook)==1,path
    assert edition.index(r'\input{chapters/049}')<edition.index(hook)<edition.index(r'\input{chapters/050}'),path
assert supplement.count(r'\chapter{')==1 and supplement.count(r'\label{fw:chapter}')==1
assert all(r'\label{fw:eq'+str(i)+'}' in supplement for i in range(1,30))
supplement_figs=supplement.count(r'\inlinechart{')
assert all(supplement.count(r'\label{fw:'+tag+'}')==1 for tag in
           ('interfaces','nav','rankq','route','two'))
assert supplement_figs>=21,supplement_figs
chapters=re.findall(r'\\input\{chapters/(\d{3})\}',src)
assert chapters==['%03d'%k for k in range(1,189)]
assert re.findall(r'\\part\{(.*?)\}',src)==['认识论','原理论','工程篇','衍生工程']
assert src.count('\\volume{')==28
draft={n:read('chapters/'+n+'.tex') for n in chapters}
assert [t for t in draft if '\\relation{N'+t+'}' not in draft[t]]==[]
alltext=read('main.tex')+read('preface.tex')+'\n'+'\n'.join(draft.values())
assert alltext.count('\\section{')==382
assert len(re.findall(r'^\\section\*\{[A-Y]　',read('cards.tex'),re.M))==25
titles=json.loads(read('notes/titles.json'))
for k,s in draft.items():
    current=[line for line in s.splitlines() if line.startswith((r'\chapter{',r'\section{'))]
    assert current==titles[k],(k,current,titles[k])
graph=json.loads(read('notes/graphs.json'))
drawn=re.findall(r'\\relation\{([NR]\d+)\}',alltext)
assert c.Counter(drawn)==c.Counter(graph.keys()) and len(drawn)==234
mapped=read('notes/migration.tsv').splitlines()[1:]
assert len(mapped)==len(set(m.split('\t')[0] for m in mapped))==172
for line in mapped:
    k,source,n,target,item=line.split('\t')
    if target=='0':
        assert item=='R001' and item in read('preface.tex')
        continue
    ch,s=map(int,target.split('.'))
    para=draft['%03d'%ch].split('\\section{')[s]
    assert '{'+item+'}' in para,(k,item,target)
    assert alltext.count('{'+item+'}')==1
legacy=list(P('legacy').glob('f*.tex'))
assert len(legacy)==126
assert sum(read(t).count('\\begin{tikzpicture}') for t in legacy)==129
assert all('includegraphics' not in read(t) for t in legacy)
assert alltext.count('\\scene{')>=5
imgs={i.name for i in P('images').glob('*.png')}
assert imgs=={name+'.png' for name in re.findall(r'\\scene\{([a-z0-9_-]+)\}',alltext)}
orig=read('notes/png-inventory.tsv').splitlines()[1:]
assert len(orig)==45
assert sum(int(x.split('\t')[-1]) for x in orig)==48
if P('../images').is_dir() and P('../includes.tex').exists():
    for row in orig:
        name,h,n=row.split('\t')
        assert hashlib.sha256((P('../images')/name).read_bytes()).hexdigest()==h
        assert all(hashlib.sha256((P('images')/x).read_bytes()).hexdigest()!=h for x in imgs)
plan=read('notes/units.tsv').splitlines()[1:]
assert len(plan)==len(set(tuple(r.split('\t')[1:3]) for r in plan))==1963
assert {r.split('\t')[0] for r in plan}==set(chapters)
from appendix_index import check as check_appendices
topic_count=alltext.count(r'\section{')+supplement.count(r'\section{')
print('4 parts, 28 volumes,',len(chapter_keys()),'chapters including 49A,',topic_count,'topics, 25 appendices,',check_appendices(),'appendix headings')
print('1963 source paths assigned (index only); 172 old illustration slots accounted for')
print('126 vector slots, 46 replacements, 188 automatic chapter diagrams,',supplement_figs,'new 49A illustrations,',len(imgs),'new concept scenes')
from edition import index
idx=index()
assert set(idx)=={k for k in chapters if r'\label{long:' in draft[k]}
assert set(idx)==set(re.findall(r'\\input\{chapters/(\d{3})\}',read('first.tex')))
for k in idx:
    expected={item for _,_,ids,_ in idx[k] for item in ids.split(',')}
    actual=set(re.findall(r'\\label\{long:([^}]+)\}',draft[k]))
    assert actual==expected,(k,expected^actual)
if '--built' in sys.argv:
    log=read('build/main.log')
    for symptom in ['Missing character:', 'Overfull ', 'undefined references', 'multiply defined', '\n! ']:
        assert symptom not in log,symptom
    aux=read('build/main.aux')
    assert aux.count(r'\newlabel{ch:')==188
    assert aux.count(r'\newlabel{d:')==234
    assert json.loads(read('build/run.json'))==json.loads(read('examples/run.json'))
    print('Labels, log and Python experiment replay passed.')
    figs=re.findall(r'\\contentsline \{figure\}\{\\numberline \{([A-Y\d.]+)\}',aux)
    assert len(figs)==len(set(figs)) and len(figs)>=2468+supplement_figs
    assert aux.count(r'\newlabel{long:')==alltext.count(r'\label{long:')
    chapters_printed,_=records('main')
    assert list(chapters_printed)==chapter_keys()
    assert [v for v in figs if v.startswith(SUPPLEMENT+'.')]==[f'{SUPPLEMENT}.{i}' for i in range(1,supplement_figs+1)]
    floor=json.loads(read('notes/figure-floor.json'))
    figcount=c.Counter(v.split('.')[0].zfill(3) for v in figs if '.' in v)
    for k in chapters:
        assert figcount[k]>=floor[k],(k,figcount[k],floor[k])
    print('All 188 previous illustration floors and chapter 49A figure numbers checked. Total:',len(figs))
    assert json.loads(read('build/stairs.json'))==json.loads(read('examples/stairs.json'))
if '--page-floor' in sys.argv:
    # Compare PDFs only after typesetting them in the same house style.
    original,rewrite=sys.argv[sys.argv.index('--page-floor')+1:][:2]
    def pages(name):
        return int(re.search(r'^Pages:\s*(\d+)',subprocess.check_output(['pdfinfo',name],text=True),re.M)[1])
    threshold=max(2522,pages(original))
    actual=pages(rewrite)
    print('required',threshold,'actual',actual)
    if actual<threshold:raise SystemExit('page count below the agreed floor')
