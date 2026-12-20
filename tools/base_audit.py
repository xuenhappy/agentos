"""Optionally run in v2 with the original project in its parent directory."""
from pathlib import Path
from collections import Counter
import re
root=Path('..')
files=[*root.glob('*.tex'),*root.glob('chapters/*.tex')]
cited={}
for f in files:
    for i,line in enumerate(f.read_text().splitlines(),1):
        for path in re.findall(r'images/([^{}]+\.png)\}',line):
            cited[f'{f.relative_to(root)}:{i}']=path
seen={}
for l in Path('png-audit.md').read_text().splitlines():
    if not re.match(r'^\| \d\d　',l): continue
    _,source,location,*more=[x.strip() for x in l.split('|')]
    if location!='未引用':seen[location]=source[3:]
assert cited==seen and len(cited)==48
originals=[root/(t+'.tex') for t in re.findall(r'^\\input\{([^}]+)\}',(root/'includes.tex').read_text(),re.M)]
assert len(originals)==142
rows=[s.split('\t') for s in Path('notes/units.tsv').read_text().splitlines()[1:]]
tagged={(f,int(key.split('.')[0])) for ch,f,key,no,title in rows}
old={(str(f.relative_to(root)),i+1) for f in originals for i,_ in enumerate(re.findall(r'^\\section\*?\{',f.read_text(),re.M))}
assert tagged==old and len(old)==1798
print('All 48 PNG placements and 1798 chapter-level source headings accounted for.')
# List substantial verbatim prose runs. Titles, equations and retained figures are outside this test.
def prose(file):
    for line in file.read_text().splitlines():
        if not line or line.startswith(('\\','%')):continue
        yield from re.findall('[一-龥]{22,}',line)
def fragments(files):
    return {s[i:i+22] for f in files for s in prose(f) for i in range(len(s)-21)}
draft=fragments(list(Path('chapters').glob('*.tex'))+list(Path('depth').glob('*.tex')))
draft |= fragments([*Path('appendix').glob('*.tex'),*Path('guides').glob('*.tex'),Path('main.tex')])
hits=fragments(originals+[root/'chapters/ch_principle_042a.tex',root/'preface.tex',root/'includes.tex',root/'appendices.tex'])&draft
print('22-Han-character uninterrupted exact-run matches in new prose:',len(hits))
for x in sorted(hits)[:20]:print(x)
