"""Verify every long-form anchor, compare both layouts, generate the bilingual-source editorial concordance."""
from pathlib import Path as P
from collections import defaultdict,Counter
from edition import index,series,outline,read
import re,subprocess
from part_index import SUPPLEMENT,chapter_keys,chapter_file,display,records
def pages(stem):
    return int(re.search(r'^Pages:\s*(\d+)',subprocess.check_output(['pdfinfo',stem+'.pdf'],text=True),re.M)[1])
def labels(stem,kind):
    return {k:(s,int(p)) for k,s,p in re.findall(r'\\newlabel\{'+kind+r':([^}]+)\}\{\{([^}]+)\}\{(\d+)\}',read(stem+'.aux'))}
def figs(stem):
    return re.findall(r'\\contentsline \{figure\}\{\\numberline \{([A-Y\d.]+)\}',read(stem+'.aux'))
idx=index();info=outline()
a,b='build/first','build/main'
e,w=labels(a,'long'),labels(b,'long')
ec,wc=labels(a,'ch'),labels(b,'ch')
assert set(e)==set(w),set(e)^set(w)
assert set(ec)==set(wc)==set(idx),set(ec)^set(idx)
ordered=chapter_keys()
starts,_=records('first')
master,_=records('main')
assert list(starts)==list(master)==ordered
assert all(starts[k]==ec[k][1] and master[k]==wc[k][1] for k in idx)
fw_count=read(chapter_file(SUPPLEMENT)).count(r'\subsection{')
f,mf=figs(a),figs(b)
assert len(f)==len(set(f))
assert set(f)=={v for v in mf if '.' in v and v.split('.')[0].zfill(3) in starts}
n,m=pages(a),pages('build/AgentOS')
keys={x for rows in idx.values() for _,_,names,_ in rows for x in names.split(',')}
assert keys==set(e),keys^set(e)
amount=''
try:
    import fitz
except ImportError:
    pass
else:
    with fitz.open('build/AgentOS.pdf') as doc:
        start=next(p for _,title,p in doc.get_toc() if title=='原稿与新版专题索引')
    amount=f'其中书末专题索引占 {m-start:,} 页。扣除专题索引、保留封底后为 {start:,} 页。'
out=['# 《智能动力学与 AgentOS》长篇重写与原书对照','',
f'长稿收录第 {series(idx)} 章及增补的第 49A 章，共 {len(ordered)} 章、{n} 页。合订研究稿 {m} 页，含四部分导读、附录 A–Y、前言、参考文献和书末专题索引。总页数比原发布说明的 2,232 页多 {m-2232:,} 页，比统一中文字体后复排的原稿 2,522 页多 {m-2522:,} 页。{amount}','',
'章号、节号和图号在两份 PDF 中相同。书前目录列至章。此表供核稿时逐段查找原文，第 49A 章是新增论述，不占用旧稿行段。以下为印刷页码，合订稿正文前另有封面与目录。原文依据 [仓库 bd6c59b](https://github.com/xuenhappy/agentos/tree/bd6c59b4c395eee6f428f688555c1c74c62a8c3c)。源文件名和行段用于定位原论述，段落覆盖不能替代逐式等价性、证明与案例审定。','',
'| 部分 | 已写长稿 | 长稿章号 | 仍为短稿 |','|---|---:|---|---:|']
for part in dict.fromkeys(t[0] for t in info.values()):
    allk=[k for k in info if info[k][0]==part]
    cur=[k for k in allk if k in idx]
    added=int('049' in cur)
    span=series(cur)+('，含增补 49A' if added else '')
    out.append(f'| {part} | {len(cur)+added} | {span} | {len(allk)-len(cur)} |')
out+=['','## 各章阅读位置','','| 章 | 长稿页 | 合订稿正文起页 | 小节 | 图 | 汉字 |','|---|---|---:|---:|---:|---:|']
han=0; ends=defaultdict(list);vols=defaultdict(list)
for j,k in enumerate(ordered):
    s=read(chapter_file(k));title=re.search(r'\\chapter\{([^}]+)\}',s)[1]
    first=starts[k]
    last=starts[ordered[j+1]]-1 if j+1<len(ordered) else n
    assert last>=first,(k,first,last)
    h=len(re.findall(r'[\u4e00-\u9fff]',s));han+=h
    count=sum(v.startswith(display(k)+'.') for v in f)
    ss=fw_count if k==SUPPLEMENT else sum(v[0].startswith(display(k)+'.') for v in e.values())
    assert ss>0 and count>0
    out.append(f'| {display(k)}　{title} | {first}–{last} | {master[k]} | {ss} | {count} | {h:,} |')
    vols[info['049' if k==SUPPLEMENT else k][1]].append(k)
out+=['',f'共 {han:,} 个汉字、{len(e)+fw_count:,} 个小节（原稿对应 {len(e):,} 个，第 49A 章增补 {fw_count} 个）、{len(f)} 幅长稿插图。汉字按章节 TeX 中的统一汉字码位统计，含标题与图中文字。外置图文件、公式符号及拉丁字母不计。合订稿含前言与致读者两幅图在内共 {len(mf)} 幅编号图。','','## 原书行段与新稿小节','','新目录对部分源章节作了拆分。同一源文件可能在几章中出现，定位表按新章号排列。章首导言或图文跨处引用时可有多个落点。']
for k,rows in idx.items():
    out+=['',f'### 第 {int(k)} 章　'+re.search(r'\\chapter\{([^}]+)\}',read('chapters/'+k+'.tex'))[1]]
    fname=''
    for file,span,ids,details in rows:
        if file!=fname:
            out+=['',f'原文件为 {file}。','','| 原稿行段 | 新稿小节 | 长稿页 | 合订稿正文页 | 内容与核对事项 |','|---|---|---|---|---|']
            fname=file
        l,r=map(int,span.split('–'));assert 0<l<=r,(file,span)
        ends[file].append((l,r,k))
        ii=ids.split(',')
        assert all(int(e[a][0].split('.')[0])==int(k) and e[a][0]==w[a][0] for a in ii),(k,ii)
        out.append(' | '.join(['| '+span,'、'.join(e[a][0] for a in ii),'、'.join(str(e[a][1]) for a in ii),'、'.join(str(w[a][1]) for a in ii),details+' |']))
src_chs=defaultdict(set)
for line in read('notes/units.tsv').splitlines()[1:]:
    k,file,*_=line.split('\t');src_chs[file].add(k)
notices=[]
for file,parts in sorted(ends.items()):
    if not P('../'+file).exists():continue
    spanlen=len(read('../'+file).splitlines())
    if not src_chs[file]<=set(idx): continue
    end=0
    for l,r,k in sorted(parts):
        if l>end+1:notices.append(f'{file} 第 {end+1}–{l-1} 行')
        end=max(end,r)
    if end<spanlen:notices.append(f'{file} 第 {end+1}–{spanlen} 行')
    if end>spanlen:notices.append(f'{file} 索引右端 {end} 超过 {spanlen}')
out+=['','## 复核范围','','- 行段定位对应各章论证。原书 142 个编入正文的源文件已全部建立行段定位。新增程序和图例采用合成数据，不能据此推断真实设备、人员或服务的性能。','- 工程内运行 python3 -m unittest discover -s tests -v 复验各章演示，运行 make pdf 与 make excerpt 生成两种排印稿。原图复核位置见 png-audit.md。','- 正式出版须进一步按原文复核全部命题的条件、证明、例外、来源、图内信息与附录规范，在相同纸张、版芯、字号、字体及图片规则下比较两版正文及总页数。']
assert set(ends)==set(src_chs) and len(ends)==142
if notices:
    out+=['','### 待核对的源行段','']+['- '+v for v in notices]; print('Unmapped',notices)
assert not notices,notices
from appendix_index import generate
generate()
if all(P('build/'+stem+'.aux').exists() for stem in ['epistemology','part2','part3','part4']):
    from part_index import run as crosscheck
    crosscheck()
    out+=['','---','',read('notes/parts.md')]
out+=['','---','',read('notes/appendix-index.md')]
P('notes/long-index.md').write_text('\n'.join(out)+'\n')
print(*out[:11],sep='\n');print(han,len(e)+fw_count,len(f),len(mf))
