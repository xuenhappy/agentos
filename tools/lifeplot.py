"""Plot the same three-coordinate series twice using two declared projections."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from spectrum import path
out=[r'\begin{tikzpicture}[essay,x=1cm,y=1cm]']
def pnt(a,b):return f'({a:.4f},{b:.4f})'
def project(p,right):
    x,y,z=p
    return pnt(8.35+1.55*x,.5+2.85*y) if right else pnt(1.2+1.56*x-.9*y,.8+.32*x+.95*y+2.25*z)
for x,y,z,tag,loc in [(4.12,0,0,'1','right'),(0,1.42,0,'2','above'),(0,0,1.9,'3','above')]:
    out.append(r'\draw[->,gray] (1.2,.8)--'+project((x,y,z),False)+' node['+loc+']{$x_'+tag+'$};')
out.append(r'\draw[->,gray] (8.35,.5)--(14.95,.5) node[right]{$t$};\draw[->,gray] (8.35,-.1)--(8.35,5.15) node[above]{$x_2$};')
colors=['blue!78!black','teal!82!black','orange!92!black','violet!92!black']
for i,color in enumerate(colors):
    label=['局部探索','学习适应','稳定运行','长期漂移'][i]
    out.append(r'\node[text='+color+'] at '+pnt(1.72+3.85*i,-.68)+'{'+str(i+1)+'　'+label+'};')
    out.append(r'\node[text='+color+'] at '+pnt(8.35+1.55*(i+.5),4.92)+'{'+str(i+1)+'};')
    out.append(r'\draw[gray!40,dotted] '+pnt(8.35+1.55*(i+1),.5)+'--++(0,4.48);')
for right in (False,True):
    for index,opt in [(2,None),(0,'gray!78'),(1,'deepblue,dashed')]:
        for i,color in enumerate(colors):
            n=256 if index==2 else 48
            coords=' '.join(project(path(i+j/n)[index],right) for j in range(n+1))
            out.append(r'\draw[line width=.59pt,'+(opt or color)+'] plot coordinates {'+coords+'};')
    for i in range(5):
        out.append(r'\fill[deepblue] '+project(path(i)[2],right)+' circle (1.25pt);')
out.append(r'\end{tikzpicture}')
Path('build').mkdir(exist_ok=True)
Path('build/lifepath.tex').write_text('\n'.join(out))
