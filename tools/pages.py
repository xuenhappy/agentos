"""Attach stable diagram numbers and printed page numbers after the final TeX pass."""
from pathlib import Path
import re
a=Path('png-audit.md')
txt=a.read_text().split('## 替换图在审阅稿中的实排位置')[0].rstrip()
aux=Path('build/main.aux').read_text()
locations=re.findall(r'\\newlabel\{d:(R\d{3})\}\{\{([^{}]+)\}\{([^{}]+)\}\{([^{}]+)\}',aux)
assert len(locations)==46
rows=['','## 替换图在审阅稿中的实排位置','','以下页码取自本次编译的纸面页码。前言用罗马数字。第一列对应上表的重绘编号。','','| 重绘编号 | 图号 | 纸面页码 | 新图题 |','|---|---|---|---|']
rows.extend('| '+' | '.join(r)+' |' for r in sorted(locations))
a.write_text(txt+'\n'+'\n'.join(rows)+'\n')
