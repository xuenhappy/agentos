"""Read new appendix anchors after typesetting, keep source headings available offline."""
import re,json
from pathlib import Path as P

def read(p):return P(p).read_text()
meta=json.loads(read('notes/appendix-source.json'))
def content(k):
    files=[k]+([k.lower()+'lab'] if k in 'CDHLPW' else [])
    return '\n'.join(read('appendix/'+name+'.tex') for name in files)
def titles(s):
    return re.findall(r'^\\subsection\*\{(.*)\}\s*$',s,re.M)
def check():
    assert len(meta)==25 and sum(len(v['sections']) for v in meta.values())==101
    cards=read('cards.tex')
    files=set(re.findall(r'\\input\{appendix/([a-zA-Z]+)\}',cards))
    assert files=={p.stem for p in P('appendix').glob('*.tex')} and len(files)==31
    off=0
    for k,v in meta.items():
        a,b=v['span']
        assert (a==off+1 or not off) and b>a
        off=b
        assert r'\section*{'+k+'　'+v['title']+'}' in cards
        s=content(k)
        assert len(titles(s))>=4 and s.count(r'\inlinechart{')>=4,k
        assert len(re.findall(r'[一-鿿]',s))>4500,k
        assert not re.search(r'\\(?:chapter|section|input|includegraphics)\b',s),k
    if P('../appendices.tex').exists():
        lines=read('../appendices.tex').splitlines()
        assert off==len(lines)
        for k,v in meta.items():
            assert lines[v['span'][0]-1]==r'\chapter{'+v['title']+'}'
            for n,h in v['sections']:assert lines[n-1]==r'\section{'+h+'}'
    return sum(len(titles(content(k))) for k in meta)
def generate():
    n=check()
    aux=read('build/main.aux')
    def page(key):
        return int(re.search(r'\\newlabel\{'+re.escape(key)+r'\}\{\{[^}]*\}\{(\d+)\}',aux)[1])
    intro=['# 《智能动力学与 AgentOS》附录对照与复验路径','',
    '以下均为合订稿的印刷页码。原书 appendices.tex 的 25 篇附录和 101 个原节按原次序列出。每篇的原节与新版小节分别列示，便于按议题联合复核。两栏之间不预设逐节一一对应。','',
    '新增实验位于附录 C、D、H、L、P、W。附录 C 的扩展对应原目录未编入的 ch_principle_042a.tex，未计入 142 个正文源文件。','',
    '| 附录 | 原文件行段 | 合订稿页码 | 新小节 | 编号图 | 汉字 |','|---|---:|---:|---:|---:|---:|']
    details=[];nh=0;nf=0
    for k,v in meta.items():
        a,b=v['span']
        start=page('ap:'+k)
        end=page('ap:'+chr(ord(k)+1))-1 if k!='Y' else page('ap:finish')
        s=content(k)
        hs=titles(s);h=len(re.findall('[一-鿿]',s));nh+=h
        f=len(re.findall(r'\\contentsline \{figure\}\{\\numberline \{'+k+r'\.\d+\}',aux))
        nf+=f
        assert f==s.count(r'\inlinechart{') and 0<start<=end,(k,start,end,f)
        intro.append(f"| {k}　{v['title']} | {a}–{b} | {start}–{end} | {len(hs)} | {f} | {h:,} |")
        details+=['',f"## 附录 {k}　{v['title']}",'','原稿各节起行如下。','']
        details+=['- '+str(num)+'　'+old for num,old in v['sections']]
        details+=['','| 新稿小节 | 合订稿印刷页 |','|---|---:|']
        for i,h in enumerate(hs,1):
            pg=page(f'au:{k}.{i}')
            assert start<=pg<=end,(k,pg)
            details.append(f'| {h} | {pg} |')
    print('Appendices',n,nh,nf,page('ap:A'),page('ap:finish'))
    intro+=['',f"附录正文共 {page('ap:finish')-page('ap:A')+1} 页、{n} 个小节、{nf} 幅编号图、{nh:,} 个汉字。字数包括图注及图表中文字。"]
    P('notes/appendix-index.md').write_text('\n'.join(intro+details)+'\n')
if __name__=='__main__':generate()
