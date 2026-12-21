"""Compare the manuscript with the 2.5 release and index adjacent arguments.

Run from the repository root after the full edition is built. A shallow
checkout may need to fetch the baseline commit first.
"""
from collections import Counter
from pathlib import Path
import re
import json
import subprocess

from part_index import chapter_file, chapter_keys, display, records

BASE = '7cbf348d95e819dc4f57f5d68910566fb4fea38f'
# The identified revisions reflect changes in notation, the time at
# which evidence is available, or the definition of the function.
# Keep both the previous and corrected expression for review.
CORRECTIONS = json.loads(Path('notes/equation-review-26.json').read_text())
changes = Counter()
metrics = Counter()
PATTERNS = {
    '标题、标签与入口': r'\\(?:chapter|section|subsection|label|input|ref|eqref|relation|scene)\*?\{[^}]+\}',
    '陈列公式': r'(?<!\\)\\\[.*?\\\]|\\begin\{(?:equation|align|alignat|multline|gather)\*?\}.*?\\end\{(?:equation|align|alignat|multline|gather)\*?\}',
    '行内数学': r'(?<!\\)\$[^$\n]+\$',
    '绘图': r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}',
}
SECTION = re.compile(r'^\\section\*?\{([^\n]+?)\}(?:\\label\{[^}]+\})?$', re.M)
SUB = re.compile(r'^\\subsection\*?\{([^\n]+?)\}(?:\\label\{([^}]+)\})?$', re.M)


def blocks(text, marker):
    hits = list(marker.finditer(text))
    return [(m[1], text[m.end():hits[i+1].start() if i+1 < len(hits) else len(text)].strip())
            for i, m in enumerate(hits)]


# Match the seven retitled units against 2.5 before checking the order of
# the retained sections. New subsections have their own stable labels.
FW_RENAMES = {
    'FWLT 的一种实现：知识结构生成与认知动力学预测': 'FWLT 的一种实现：逐轮生成参数的语言模型',
    '同一组权重怎样接受两种不同的要求': '同一张地图，怎样逐轮改变读法',
    '先使改造前后的计算相等': '从改变次序到控制探索宽度',
    '只预报下一次选择需要知道的事': '从读图和试走中学习导航规律',
    '从已有模型开始训练': '让预报与改稿在同一条路径上学习',
    '一张四行表上的三次检验': '从逐轮改向到四行表的对照',
    '把两类试验接到一个主体上': '任务切回来时，怎样重新读图',
}
FW_ADDITIONS = ('navigate', 'taskdecode', 'interfaces', 'rank', 'moe', 'learnnav', 'two')


def compare_fw_figures(old, new):
    a, b = [re.findall(PATTERNS['绘图'], src, re.S) for src in (old, new)]
    assert (len(a),len(b)) == (16,21)
    # 5 and 9 have new wiring. 10–13 and 17 are additions.
    markers = {5:'生成当轮参数', 9:'增量与温度', 10:'混合任务',
               11:'JEPA', 12:'逐项乘', 13:'0.119/11.9/88.1', 17:'第二轮/-0.50/0.378/0.269'}
    for i, mark in markers.items():
        assert mark in b[i-1], i
    assert [fig for n,fig in enumerate(a,1) if n not in (5,9)] == [
        fig for n,fig in enumerate(b,1) if n not in markers]


def compare(path):
    new = path.read_text()
    old = subprocess.check_output(['git','show',f'{BASE}:{path}']).decode()
    fw = str(path)=='depth/fwlt49a.tex'
    added = set()
    if fw:
        for title, revised in FW_RENAMES.items():
            assert '{'+title+'}' in old and '{'+revised+'}' in new
            old = old.replace('{'+title+'}', '{'+revised+'}')
        additions = {'fw:'+k for k in FW_ADDITIONS}
        added = {m[1] for m in SUB.finditer(new) if m[2] in additions}
        assert len(added) == len(additions)
    counts = []
    for pattern in (SECTION, SUB):
        a, b = blocks(old, pattern), blocks(new, pattern)
        retained = [(h,y) for h,y in b if pattern!=SUB or h not in added]
        assert [h for h, _ in a] == [h for h, _ in retained], path
        unchanged = [h for (h, x), (_, y) in zip(a, retained)
                     if re.sub(r'\s+', '', x) == re.sub(r'\s+', '', y)]
        kind = '附录' if path.parent.name=='appendix' else '正文'
        metrics[kind+('节' if pattern==SECTION else '小节')] += len(b)-len(unchanged)
        counts.append(len(b))
    for name, pattern in PATTERNS.items():
        before, after = [Counter(re.findall(pattern, src, re.S)) for src in (old, new)]
        if name == '绘图' and fw:
            compare_fw_figures(old, new)
            continue
        if name == '绘图' and str(path) == 'chapters/161.tex':
            # 本章修订的图内文字，纵轴对应范数界。保留其余绘图代码的逐字比较。
            removed = list((before - after).elements())
            assert len(removed) == 1 and removed[0].count('幅度上界') == 1
            corrected = removed[0].replace('幅度上界', '范数上界')
            assert after[corrected] == before[corrected] + 1
            before[removed[0]] -= 1
            before[corrected] += 1
        if name == '行内数学':
            metrics['行内修改'] += sum((before-after).values())
            metrics['行内新增'] += sum((after-before).values())
            continue
        if name == '陈列公式':
            for item in CORRECTIONS.get(str(path), []):
                assert before[item['before']] and after[item['after']], path
                before[item['before']] -= 1
                before[item['after']] += 1
                changes[str(path)] += 1
            metrics['新增公式'] += sum((after-before).values())
            metrics['陈列公式'] += sum(after.values())
        if before - after:
            raise ValueError((path, name, list((before-after).keys())[:1]))
    return new, counts


def main():
    changes.clear()
    metrics.clear()
    starts, _ = records('main')
    aux = Path('build/main.aux').read_text()
    page = {label:int(pg) for label, pg in re.findall(
        r'\\newlabel\{((?:long|fw):[^}]+)\}\{\{[^}]*\}\{(\d+)\}',aux)}
    keys = chapter_keys()
    assert list(starts) == keys
    volume = {}
    for block in Path('includes.tex').read_text().split(r'\volume{')[1:]:
        for key in re.findall(r'\\input\{chapters/(\d+)\}',block):
            volume[key] = block.split('}',1)[0]
    volume['49A'] = volume['049']
    rows, prev = [], None
    sections = subsections = 0
    for k in keys:
        src, (ns, nb) = compare(Path(chapter_file(k)))
        sections += ns
        subsections += nb
        # Sample the transition into the second section, or into the
        # controller-design discussion for the nine-section FWLT chapter.
        splits = list(SECTION.finditer(src))
        pairs = list(SUB.finditer(src))
        if len(splits) == 1:
            # One-section chapters. Select where the running case changes.
            boundary = pairs[{'002':6, '044':5, '083':8, '098':9}[k]].start()
        else:
            boundary = splits[4 if k=='49A' else 1].start()
        left = [m for m in pairs if m.start()<boundary][-1]
        right = next(m for m in pairs if m.start()>boundary)
        if prev != volume[k]:
            prev=volume[k]
            rows.extend(['', '### '+prev, '',
                         '| 章 · 起页 | 小节数 | 前一个问题 | 接着讨论什么 |',
                         '|---|---:|---|---|'])
        rows.append(f'| {display(k)} · {starts[k]} | {nb} | {left[1]}（{page[left[2]]}） | {right[1]}（{page[right[2]]}） |')
    app = sum(compare(p)[1][1] for p in sorted(Path('appendix').glob('*.tex')))
    for folder in ('guides', 'depth'):
        for path in Path(folder).glob('*.tex'):
            if path.stem != 'fwlt49a':
                compare(path)
    assert (len(keys), sections, subsections) == (189,391,2419+len(FW_ADDITIONS))
    assert all(f'fw:eq{n}' in page for n in range(1,30))
    assert all("fw:"+k in page for k in (*FW_ADDITIONS,"nav","rankq","route"))
    assert changes == Counter({k:len(v) for k,v in CORRECTIONS.items()})
    print(metrics)
    fw=starts['49A']
    report = f"""# 智能动力学与 AgentOS 2.6　逐章衔接复核

## 先读配送车绕行的这几页

[推导、算法与案例复核](rigor.md)列出各章的具体问题与改动。下表给出合订本印刷页码。

第 48 章给了车三秒，算清全程却要五秒。读者可以先问，第几秒已有足够证据转弯？到第 49 章，再看同一地址参与多轮路线比较，为何自身一次也没变。第 49A 章把时间停在第一句出库通知已发出、第二句路线通知尚未发出的瞬间。桥封了，车应撤下哪一句，又欠谁一个交代？

| 合订本正文页 | 顺着问题往下读 |
|---|---|
| {fw}–{page['fw:three']} | 从停车区未发完的通知走到五年写书计划。反例改变了作者知道的事实，距付印只剩十分钟改变的是他接下来先检查什么。这里引出调制。 |
| {page['fw:tick']} | 三次查询只拿到同一张旧通行证。由重复检索引出自我感知、背景影响与当前调制各自的职责，再看同一个起点如何生成有效参数并发起召回。 |
| {page['fw:paths']}–{page['fw:interfaces']-1} | 现实、地图和读图经验各能说明什么？同一张图上，从混合任务的折中，算到固定适配和每轮证据的作用。 |
| {page['fw:interfaces']}–{page['fw:clock']} | 两辆车的 SPC 读数相同，上一次扑空留下的戒备却不同。顺着图 49A.11 看 TCE 如何使用 AHC 与 SPC，再分开低秩改向与温度调节。 |
| {page['fw:suff']}–{page['fw:eq18']} | 两张此刻都有效的许可，等两秒以后会不会同时失效？先让读数漏掉到期时间，再让训练样本漏掉已执行的操作，分别求两种预报的误差下界。 |
| {page['fw:jepa']}–{page['fw:eq17']} | 恢复操作条件后，两份同义通报仍会受到不同的逐字预测惩罚。将联合嵌入预测架构（JEPA）的训练目标写成可比较的后继，再查编码是否抹掉了许可的差别。 |
| {page['fw:learnnav']}–{page['fw:two']+1} | 在两条边上学习一次改向，单独切换 AHC 背景，再撤销一条路的访问许可。后面的四行表实验另作基线。 |
| {page['fw:regret']}、{page['fw:q4']}、{page['fw:value']} | 将递推误差、选错操作的损失和实测四步误差对读。算准第四步和提高交付收益分别需要怎样的证据？ |
| {page['fw:join']}–{starts['050']} | 工作区清空后，作者还要交回校样。既然责任穿过了中断，评价修正一次证明用了多久，又该从哪一刻开始？第 50 章接着讨论评价窗口。 |

## 贯穿四部分的案例

- 第 1、45、81、98 章先后把提前减速解释为可观察到的变化、有时效的经验、可受反例检验的规则和可能跨地点迁移的能力。第 188 章回看没有停步的一次落足，检验旧指标是否错过了改变。
- 第 126 至 131 章先从软件对象、接口和技能编译看学习，再追查类比何处失效，以及在线记忆和慢速更新如何分别验收。
- 第 140 至 145 章沿一只蓝杯检验事件绑定、事实与补全、换板后记忆的保留、软件回放和迟到的观测。最后才分解一次回想究竟慢在搜索还是读盘。
- 第 159 至 164 章由值班时一次控制选择追到观测、背景调节、执行和多回路稳定性。撤销一条错误的折叠规则时，揭示错误的那次独立报警仍要留下来。
- 第 171 至 181 章把演练造成的信任损伤带到后续任务中，分开复查读数、调制、记忆取样、身份解释和长期选择。

## 逐章对读

表内为合订本正文页脚。每章列出两个相邻的小节标题。除第 2、44、83、98 章各只有一节，取节内转折外，其余均跨节选取，括号中是小节起页。建议从左栏所在小节的最后一段读至右栏的第一个例子或公式，检查前一段留下的问题能否说明后文为何需要这一步。

对照 2.5 版 7cbf348，正文共 {len(keys)} 章、{sections} 节、{subsections:,} 个小节，附录含 {app} 个小节。第 49A 章的改名项按对应关系对读，新增七个小节计入改动。比较源文时，略去空白后有 {metrics['正文节']} 节、{metrics['正文小节']:,} 个正文小节及 {metrics['附录小节']} 个附录小节发生直接改动。章首、独立插段及导读另计。未改动的段落保留原文。文字差异不能衡量行文质量。

各章与附录的标题、标签、插图代码和引用均作了对照。第 49A 章重绘第 5、9 图，新增第 10 至 13 图和第 17 图，其余 14 幅按原顺序逐一比对。第 161 章一处纵轴由幅度上界改为范数上界。前言总图与导读的修订另见复核表。对识别到的 {metrics['陈列公式']:,} 组陈列公式，保留原式或依[公式修订对照](equation-review-26.json)核对 {sum(changes.values())} 处改写，另增 {metrics['新增公式']} 组。行内数学按源码统计，有 {metrics['行内修改']} 项原写法改变或移出行内，新增或改写后出现 {metrics['行内新增']} 项。此项不判断数学等价性。
"""
    Path('notes/continuity.md').write_text(report+'\n'.join(rows)+'\n')
    print(len(keys),sections,subsections,app)


if __name__ == '__main__':
    main()
