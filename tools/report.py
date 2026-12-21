"""Update print & test statistics only after both editions have passed all checks."""
from collections import Counter
from pathlib import Path as P
from edition import read,index
from part_index import chapter_keys,SUPPLEMENT
import json,re,subprocess,sys,unittest
sys.path.insert(0,'.')
def pages(file):
    data=subprocess.check_output(['pdfinfo',file],text=True)
    return int(re.search(r'^Pages:\s*(\d+)',data,re.M)[1])
def figures(stem):
    return re.findall(r'\\contentsline \{figure\}\{\\numberline \{([A-Y\d.]+)\}',read('build/'+stem+'.aux'))
s=unittest.defaultTestLoader.discover('tests')
def cases(s):
    for t in s:
        if isinstance(t,unittest.TestSuite):yield from cases(t)
        else:yield t
stats=Counter(t.__class__.__module__.removeprefix('test_') for t in cases(s))
res=unittest.TextTestRunner(verbosity=0).run(s)
assert res.wasSuccessful() and res.testsRun==sum(stats.values()) and not res.unexpectedSuccesses
assert all("torch" in reason.lower() for _,reason in res.skipped),res.skipped
passed=res.testsRun-len(res.skipped)
for test,reason in res.skipped:
    stats[test.__class__.__module__.removeprefix("test_")]-=1
summary=f"通过 {passed} 项，跳过 {len(res.skipped)} 项可选 PyTorch 测试" if res.skipped else f"通过 {passed} 项"
samples=[]
mapping=json.loads(read('notes/implementation-index.json'))
for p in P('.').glob('*.py'):
    k=p.stem
    number=mapping[k]
    example=P('examples')/(k+'.json')
    if k=='kernel':example=P('examples/run.json')
    tests='[测试](../tests/test_'+k+'.py)' if k in stats else ('[可选路径](../tests/test_episode_particles.py)' if k=='episode_neural' else '—')
    samples.append((int(re.match('[0-9]+',number)[0]) if number[0].isdigit() else 0,k,
                 '| '+' | '.join([number,'['+k+'.py](../'+k+'.py)',str(stats[k]),tests,'[样本](../'+str(example)+')' if example.exists() else '—'])+' |'))
out=['# 章节程序与复验入口','',
f'本次发现 {res.testsRun} 项测试，{summary}。以下按模块列出已通过数量。有些测试在内部枚举多组输入，表中只按测试方法计数。用于核对书中的条件与反例，均为小规模构造试验。'.replace('列出；','列出。'),'',
'在工程根目录运行 python3 -m unittest discover -s tests -v。查看单章时可先阅读对应测试中的断言，再对照程序输入和输出。表格中的样本为已保存的演示数据，未单列样本的模块从测试文件即可查看构造条件。','',
'| 章 | 实现 | 测试数 | 输入与断言 | 已保存记录 |','|---|---|---:|---|---|']
out.extend(z for n,k,z in sorted(samples))
support='examples/fwlt49a'
supp_tests=unittest.TestLoader().discover(support)
supp_result=unittest.TextTestRunner(verbosity=0).run(supp_tests)
assert supp_result.wasSuccessful() and supp_result.testsRun>0 and not supp_result.skipped
out+=['','## 第 49A 章的实验复核','',
      f'另做 {supp_result.testsRun} 项独立复核，全部通过。[实验说明与记录](../examples/fwlt49a/README.md)列出四行表枚举、分支收益和跨种子汇总的方法。两条边的导航算例从头拟合六个参数，另测 AHC 背景与回执的可见时刻。四行表部分只复算归档记录。']
if res.skipped:
    out+=['','## 当前环境未执行的可选路径','']+[f'- {t.id()} （{reason}）' for t,reason in res.skipped]
P('notes/experiments.md').write_text('\n'.join(out)+'\n')
n=len(chapter_keys())
sizes=[pages('build/'+fn+'.pdf') for fn in ['AgentOS','first','epistemology']]
assert sizes[1] >= 2415, ('正文单册页数低于复排下限', sizes[1])
f,e,i=[figures(name) for name in ['main','first','epistemology']]
assert {x for x in e if x.split('.')[0].isdigit() and int(x.split('.')[0])<=26}==set(i)
added=[x for x in e if x.startswith(SUPPLEMENT+'.')]
assert added and added==[x for x in f if x.startswith(SUPPLEMENT+'.')]
assert len(f)>=len(e)>len(i)
t=read('notes/validation.md')
row='| 49A | [动态导航与查表复核](../examples/fwlt49a/README.md) | 导航算例训练 20 份、留出 12 份。四行表枚举 4,096 种留出准备 | 检验改向、调温、背景、授权与回执到达顺序，核对来源遮蔽、召回遮蔽、分支收益与跨种子汇总。独立检验局部外推与跨阶段交接 |'
t=re.sub(r'^\| 49A \| .*?\n','',t,flags=re.M)
t=t.replace('| 52–56 | control |',row+'\n| 52–56 | control |')
t=re.sub('共运行 [0-9]+ 项单元测试[。，].*?(?=实验结果用于)',f'共运行 {res.testsRun} 项单元测试，{summary}。第 49A 章另通过 {supp_result.testsRun} 项独立复核。各章新增实现和测试入口见 [程序清单](experiments.md)。',t)
t=re.sub('(?:沿用 123 个非 PNG|126 个矢量图位).*?正文插图。',f'126 个矢量图位保留或重绘，46 处原图内容另行重画。第 49A 章新增 {len(added)} 幅图，全书另有 {len(list(P("images").glob("*.png")))} 张新生成的实物风格概念场景。按排版编号共 {len(f)} 幅，含前言及致读者两幅。单独长稿有 {len(e)} 幅，其中第一部分 {len(i)} 幅。逐章检查上版长稿 2,263 幅正文插图的数量下限。封面和封底不算正文插图。',t)
t=re.sub('本轮合订稿共 [^\n]+',f'本轮合订稿共 {sizes[0]:,} 页，含封面封底，与原发布说明 2,232 页相比为 {sizes[0]-2232:+,} 页。比复排基线 2,522 页多 {sizes[0]-2522} 页。正文单册 {sizes[1]} 页，含 {n} 章，保留原有 188 个章号并增补第 49A 章。第一部分单册含封面与目录共 {sizes[2]} 页。合订本与四册的目录和书签均列到章。新旧行段与长稿、合订稿页码对应见 [章节对照](long-index.md)。',t)
t=t.split('## 5　分页说明与成书抽查')[0].rstrip()+'\n'
try:
    import fitz
except ImportError:
    pass
else:
    from verify_pdf import audit
    result=audit('build/AgentOS.pdf')
    with fitz.open('build/AgentOS.pdf') as doc:
        toc=doc.get_toc()
        body=next(p for _,label,p in toc if label.startswith('第一部分 '))
        appendix=next(p for _,label,p in toc if label.startswith('附录　符号'))
    assert appendix - body >= 2415, ('正文页数不足', appendix - body)
    without=sizes[0]-result['index_pages']
    t+=f'''
## 5　分页说明与成书抽查

合订本 {sizes[0]:,} 页，其中书末专题索引 {result["index_pages"]:,} 页。扣除专题索引、保留封底后共 {without:,} 页，较发布说明的 2,232 页相差 {without-2232:+,} 页，较本地复排的 2,522 页相差 {without-2522:+,} 页。复排原书有部分引文键未解析，此处仅比较版面体量。

以第一部分扉页为起点，至附录前一页为止，复排原稿为第 52 至 2,466 个 PDF 页面，共 2,415 页。新版为第 {body} 至 {appendix-1:,} 个 PDF 页面，共 {appendix-body:,} 页，包含图表、标题页、四部分导读与篇首语。按此口径，比 2.5 版的 2,431 页多 {appendix-body-2431} 页，比复排原稿多 {appendix-body-2415} 页。正文单册再扣除四部分扉页与导读后为 {sizes[1]:,} 页，比复排原稿多 {sizes[1]-2415} 页。另见[逐章修订记录](rigor.md)。两版分章与附录编排不同，页数和目录覆盖都不足以确认每一项推导与案例等价。

已核对 {result["bookmarks"]:,} 个书签和 {result["internal"]:,} 处内部链接的目标页范围。书末 {result["sources"]:,} 处原稿链接按地址逐项核对，指向新版 {result["destinations"]:,} 个不同小节的链接按排印标签和页码复核。书前目录与正文书签截止于章，专题索引仍可直达小节。本轮未执行 Lean 编译。
'''
P('notes/validation.md').write_text(t)
print(sizes,len(f),len(e),len(i),n,len(samples),summary)
