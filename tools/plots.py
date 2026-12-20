import sys,json,pathlib,math
sys.path.insert(0,'.')
import kernel
b=pathlib.Path('build'); b.mkdir(exist_ok=True)
e=kernel.experiment()
(b/'run.json').write_text(json.dumps(e,indent=2,ensure_ascii=False)+'\n')
def plot(name,ys,labels,caption,limits,dx=1,x0=0):
    out=['\\inlinechart{\\begin{tikzpicture}[x=1cm,y=1cm,font=\\small]']
    a,c=limits
    Y=lambda t:3.4*(t-a)/(c-a)
    m=len(ys[0])-1;X=lambda j:12.8*j/m
    for j in range(5):
        t=a+(c-a)*j/4
        out.append(r'\draw[black!12] (0,%.3f) -- (12.8,%.3f);\node[left] at (0,%.3f) {%g};'%(Y(t),Y(t),Y(t),t))
    for j in range(0,m+1,dx):
        out.append(r'\node[below] at (%.3f,0) {%d};'%(X(j),j+x0))
    for j,(line,lab) in enumerate(zip(ys,labels)):
        color=['cyanink','warmgold','blue!70!black'][j]
        coords=' '.join('(%.4f,%.4f)'%(X(i),Y(t)) for i,t in enumerate(line))
        out.append(r'\draw[%s,thick] plot[mark=*,mark size=1.1pt] coordinates {%s};'%(color,coords))
        out.append(r'\node[anchor=west,text=%s] at (%.2f,3.84) {--- %s};'%(color,j*4.25,lab))
    out.append('\\end{tikzpicture}}{'+caption+'}')
    (b/(name+'.tex')).write_text('\n'.join(out)+'\n')
plot('loop',[[r[i] for r in e['workspace']] for i in (2,3)],['第一槽','第二槽'],'双槽循环的逐拍状态。横轴为内部轮次，纵轴为槽值。',(0,.8),1,1)
plot('delay',[e['no_delay'],e['delayed']],['无延迟','延迟一拍'],'同一增益 1.1 下的两条模拟轨迹。横轴为更新次数，纵轴为残差。',(-4,4),5)
plot('control',[[r[i] for r in e['control']] for i in (1,2,3)],['SPC 观测','AHC 慢量','TCE 执行'],'刺激撤去后的分层回落。横轴为样本号，每拍半秒。',(0,1),2)
plot('half',[[8,7,4,6,2],[4]*5],['净收益','初始值的一半'],'首次减半后仍可回升。横轴为示例年龄，纵轴为净功能收益。',(0,8))
plot('recovery',[[.15,.3,.91,.65,.9,.92,.95],[.9]*7],['功能得分','阈值'],'瞬时达标和持续恢复。横轴从扰动发生时起计。',(0,1))
p=e['accepted']['wet'][0]
(b/'brier.tex').write_text(r'''\inlinechart{\begin{tikzpicture}[x=1cm,y=1cm]
\foreach \a/\v/\t/\c in {0/.25/旧规则/cyanink,1.0/%f/条件匹配/teal,2.0/%f/条件反转/warmgold}{
\node[left] at (0,-\a){\t};\fill[\c] (0,-\a-.23) rectangle (12*\v,-\a+.23);
\node[right] at (12*\v,-\a) {\pgfmathprintnumber[precision=3]{\v}};}
\end{tikzpicture}}{同一候选规则的平均平方损失。数值越低越好，数据来自构造的分层试验。}
'''%((1-p)**2,p*p))
import stairs
r=stairs.run()
(b/'stairs.json').write_text(json.dumps(r,indent=2)+'\n')
s=[r'\inlinechart{\begin{tikzpicture}[x=1cm,y=1cm,font=\small]']
s+=[r'\node[anchor=west,cyanink] at (0,1){旧机身 A};\node[anchor=west,warmgold] at (3,1){逆转条件 B};']
for j,(name,label) in enumerate(zip(r['A']['means'],['从不试探','只在旧地点','一律试探','只看表面','附版本条件'])):
    s.append(r'\node[left] at (0,%.3f){%s};'%(-j,label))
    for h,(body,color) in enumerate([('A','cyanink'),('B','warmgold')]):
        v=r[body]['means'][name]
        s.append(r'\fill[%s](0,%.3f) rectangle ++(%.3f,.27);\node[right] at (%.3f,%.3f){%g};'%(color,-j+.04-.34*h,3.8*v,3.8*v,-j+.175-.34*h,v))
(b/'stairs.tex').write_text('\n'.join(s+[r'\end{tikzpicture}}{每种策略在四种条件下的平均代价，越低越好。机身 B 刻意颠倒风险，作为迁移反例。}']))
