"""Index the exact locations of candidate proof, derivation and case passages.
No automatic claim of semantic equivalence. Run beside the original sources.
"""
from pathlib import Path as P
from collections import Counter,defaultdict
from edition import read,index
import re,json,sys
url='https://github.com/xuenhappy/agentos/blob/bd6c59b4c395eee6f428f688555c1c74c62a8c3c/'
cats={
 '陈列公式':r'\\\[|\$\$|\\begin\{(?:equation|align|alignat|gather|multline|displaymath|eqnarray)\*?\}|\\\(\\displaystyle',
 '命题与推证':r'证明|定理|引理|命题|推论|推导|反证法|数学归纳|由此可得|可推出|\\begin\{(?:proof|lemma|theorem|corollary|proposition)',
 '实例与反例':r'例如|举例|为例|典型情形|案例|算例|示例|反例|比如|情境实验|例题|实例|\\begin\{example',
 '算法与程序':r'伪代码|算法|\\begin\{(?:algorithm|lstlisting|verbatim)|^def |^class ',
}
patterns={k:re.compile(p) for k,p in cats.items()}
def marks(s):
 c=defaultdict(list);dollar=False
 for i,x in enumerate(s.splitlines(),1):
  x=re.split(r'(?<!\\)%',x)[0].strip()
  if not x:continue
  for k,p in patterns.items():
   if k=='陈列公式' and '$$' in x:
    if not dollar:c[k].append(i)
    if x.count('$$')%2:dollar=not dollar
   elif p.search(x):c[k].append(i)
 return c
def labels(fn):
 return {k:(ch,pg) for k,ch,pg in re.findall(r'\\newlabel\{long:([^}]+)\}\{\{([^}]+)\}\{(\d+)\}',read('build/'+fn+'.aux'))}
def run(source_dir=P('..')):
    idx=index()
    src={s:marks(read(source_dir/s)) for s in {name for items in idx.values() for name,*_ in items}}
    assert len(src)==142
    # Check every original body line, including passages without any category marker.
    covered = defaultdict(set)
    for entries in idx.values():
        for file, span, *_ in entries:
            lo, hi = map(int, span.split('–'))
            covered[file].update(range(lo, hi + 1))
    for file, positions in covered.items():
        content = read(source_dir / file).splitlines()
        missing = [i for i, text in enumerate(content, 1)
                   if i not in positions and text.strip() and not text.lstrip().startswith('%')]
        assert not missing, (file, missing)
    total=Counter()
    for d in src.values():
        for k,positions in d.items():total[k]+=len(positions)
    out=['# 推导、公式与案例的逐段复核入口','',
    '原稿取自 bd6c59b 正文编入的 142 个文件。按公式开启标记和关键词定位候选行，点击原行段可到固定版本查看。数字是命中行号，既不等于独立公式或命题数，也不代表已经逐项证明等价。未写关键词的叙述、行内公式、图内细节和跨段论证仍须结合上下文检查。各行列出的新节和页码是承接这一段的审阅范围。','',
    '复核时依次检查对象与量纲、前提和定义域、推导中间步骤、边界与失败条件、实例输入及结果，再判断需要更正哪一处。下表保留没有匹配标记的行段，便于从头复核。','',
    '合订本的前言及四部分导读承接原 main.tex 的致读者、preface.tex 和 includes.tex 的编首论述。附录对照另见附录索引。','',
    '| 候选类别 | 原稿命中行数 |','|---|---:|']+['| '+k+' | '+str(total[k])+' |' for k in cats]
    u=labels('first');v=labels('main')
    rows=['新章\t新小节\t正文单册页\t合订本印刷页\t原文件\t原行段\t'+'\t'.join(cats)+'\t原稿链接\t主题']
    for ch,items in idx.items():
        name=re.search(r'\\chapter\{(.+?)\}',read('chapters/'+ch+'.tex'))[1]
        out+=['','## 第 '+str(int(ch))+' 章　'+name]
        prev=None
        for file,span,keys,topic in items:
            if prev!=file:
                out+=['',file,'','| 原行段 | 承接小节 | 合订本页 | 公式行 | 推证行 | 实例行 | 算法行 |','|---|---|---|---|---|---|---|']
                prev=file
            lo,hi=map(int,span.split('–'))
            link=url+file+f'#L{lo}-L{hi}'
            ids=keys.split(',')
            nums='、'.join(u[q][0] for q in ids)
            full='、'.join(dict.fromkeys(v[q][1] for q in ids))
            part='、'.join(dict.fromkeys(u[q][1] for q in ids))
            cells=['、'.join(str(i) for i in src[file][k] if lo<=i<=hi) or '—' for k in cats]
            rows.append('\t'.join([ch,nums,part,full,file,span,*cells,link,topic]))
            out.append('| '+' | '.join([f'[{span}]({link})',nums,full,*cells])+' |')
    P('notes/review.md').write_text('\n'.join(out)+'\n')
    P('notes/review.tsv').write_text('\n'.join(rows)+'\n')
    print(len(rows)-1,total)
if __name__=='__main__':run(P(sys.argv[1]) if len(sys.argv)>1 else P('..'))
