"""Compare the manuscript with the 2.2 release and index adjacent arguments.

Run from the repository root after the full edition is built. A shallow
checkout may need to fetch the baseline commit first.
"""
from collections import Counter
from pathlib import Path
import re
import subprocess

from part_index import chapter_file, chapter_keys, display, records

BASE = '1130cad58799fb38a32dea797a36782107128a77'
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


def compare(path):
    new = path.read_text()
    old = subprocess.check_output(['git','show',f'{BASE}:{path}']).decode()
    counts = []
    for pattern in (SECTION, SUB):
        a, b = blocks(old, pattern), blocks(new, pattern)
        assert [h for h, _ in a] == [h for h, _ in b], path
        unchanged = [h for (h, x), (_, y) in zip(a, b)
                     if re.sub(r'\s+', '', x) == re.sub(r'\s+', '', y)]
        assert not unchanged, (path, unchanged)
        counts.append(len(a))
    for name, pattern in PATTERNS.items():
        before, after = [Counter(re.findall(pattern, src, re.S)) for src in (old, new)]
        if before - after:
            raise ValueError((path, name, list((before-after).keys())[:1]))
    return new, counts


def main():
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
    assert (len(keys), sections, subsections) == (189,391,2419)
    assert all(f'fw:eq{n}' in page for n in range(1,30))
    fw=starts['49A']
    report = f"""# 智能动力学与 AgentOS 2.3　逐章衔接复核

## 先读配送车绕行的这几页

第 48 章给了车三秒，算清全程却要五秒。读者可以先问，第几秒已有足够证据转弯？到第 49 章，再看同一地址参与多轮路线比较，为何自身一次也没变。第 49A 章把时间停在第一句出库通知已发出、第二句路线通知尚未发出的瞬间。桥封了，车应撤下哪一句，又欠谁一个交代？

| 合订本正文页 | 顺着问题往下读 |
|---|---|
| {fw}–{page['fw:three']} | 从桥头短暂停车走到五年写书计划。反例改变了作者知道的事实，距付印只剩十分钟改变的是他接下来先检查什么。这里引出调制。 |
| {page['fw:tick']} | 三次查询只拿到同一张旧通行证。由重复检索引出自我感知、背景影响与当前调制各自的职责，再看一轮计算的四步。 |
| {page['fw:paths']}–{page['fw:eq14']} | 把桥名换掉，再只改剩余算时。对照两次变化，分开信号内容和影响读写的调制条件。 |
| {page['fw:jepa']}–{page['fw:eq17']} | 两份同义通报会受到不同的逐字预测惩罚。先挑出必须保留的许可、出库与承诺，再进入联合嵌入预测架构（JEPA）及其训练式。 |
| {page['fw:join']}–{starts['050']} | 工作区清空后，作者还要交回校样。既然责任穿过了中断，评价修正一次证明用了多久，又该从哪一刻开始？第 50 章接着讨论评价窗口。 |

## 其余几条可连续抽读的线索

- 第 1、45、81、98 章先后把提前减速解释为可观察到的变化、有时效的经验、可受反例检验的规则和可能跨地点迁移的能力。第 188 章回看没有停步的一次落足，检验旧指标是否错过了改变。
- 第 126 至 131 章先从软件对象、接口和技能编译看学习，再追查类比何处失效，以及在线记忆和慢速更新如何分别验收。
- 第 140 至 145 章沿一只蓝杯检验事件绑定、事实与补全、换板后记忆的保留、软件回放和迟到的观测。最后才分解一次回想究竟慢在搜索还是读盘。
- 第 159 至 164 章由值班时一次控制选择追到观测、背景调节、执行和多回路稳定性。撤销一条错误的折叠规则时，揭示错误的那次独立报警仍要留下来。
- 第 171 至 181 章把演练造成的信任损伤带到后续任务中，分开复查读数、调制、记忆取样、身份解释和长期选择。

## 逐章对读

表内为合订本正文页脚。每章列出两个相邻的小节标题。除第 2、44、83、98 章各只有一节，取节内转折外，其余均跨节选取，括号中是小节起页。建议从左栏所在小节的最后一段读至右栏的第一个例子或公式，检查前一段留下的问题能否说明后文为何需要这一步。

以 2.2 版 1130cad 为底稿。{len(keys)} 章的 {sections} 节、{subsections:,} 个小节及附录的 {app} 个小节，在去除空白后均有文本差异。另核对标题、标签、常用公式环境与绘图代码中的原有项目。数字衡量改动范围，不能判定每段行文的流畅度，也不能代替对证明和案例的语义审读。
"""
    Path('notes/continuity.md').write_text(report+'\n'.join(rows)+'\n')
    print(len(keys),sections,subsections,app)


if __name__ == '__main__':
    main()
