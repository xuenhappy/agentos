"""Render the chapter's data figures. Recompute the trajectories before plotting."""
from simulate import analyze, save_trace, save_samples, ROOT, BOARD
import argparse
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

INK, TEAL, GOLD, RED = '#193634','#166961','#8b530d','#a63f25'
MAP = LinearSegmentedColormap.from_list('ink',
    ['#f8f5e9','#c1dfce','#6db4a7','#267c74','#114855','#112837'])
# Fixed before rendering. Units: amplitude, amplitude/s, message magnitudes,
# ratio, local extrapolation error and seconds since last refresh.
CAP = np.array([1.1,25,1,8,.75,.5,.5,.5])
NAMES = ['常态行进','制动指令','报告待选','核心采纳','恢复行进']
STAMPS = list('ABCDE')
DEST = ROOT.parents[1]/'images'/'fwlt_board'


def configure():
    from matplotlib.font_manager import findfont, FontProperties
    for font in ('Noto Sans CJK JP','Noto Serif CJK JP','Source Han Sans SC',
                 'Microsoft YaHei','PingFang SC','SimHei','WenQuanYi Zen Hei'):
        try:
            findfont(FontProperties(family=font),fallback_to_default=False)
            break
        except ValueError:
            continue
    else:
        raise RuntimeError('Install a Simplified Chinese font such as Noto CJK.')
    mpl.rcParams.update({'font.family':font,'text.color':INK,'xtick.color':INK,
                         'ytick.color':INK,'axes.labelcolor':INK,'font.size':11,
                         'axes.unicode_minus':False,'axes.linewidth':.6})


def save(fig, path):
    fig.savefig(path,dpi=290,facecolor='#faf8f0',metadata={'Software':'Chapter 64B'})
    plt.close(fig)


def heatmap(x, picks, detail, path):
    data = x[picks][:,BOARD] if detail else x[picks]
    n = data.shape[1]
    values = np.sqrt(np.clip(data/CAP,0.,1.))
    if detail:
        start = [0,12,28,44,46,66]
        names = ['输入提议','语义提议','输出提议','SPC','公共读区']
    else:
        start = [0,224,576,704,768,1024]
        names = ['输入专家','语义专家','输出专家','公共区','锚点']
    h = 6.4 if detail else 7.0
    fig = plt.figure(figsize=(10.4,h))
    left, step, width, bot, top = .156,.169,.153,.157,.84
    letters = list('ADIOXCPF')
    for p,k in enumerate(picks):
        ax = fig.add_axes([left+p*step,bot,width,top-bot])
        # No row pooling. At this resolution each slot has at least one pixel.
        ax.imshow(values[p],aspect='auto',cmap=MAP,interpolation='nearest',
                  vmin=0,vmax=1,extent=[0,8,n,0])
        ax.set_ylim(n,0)
        ax.set_xticks(np.arange(8)+.5,letters,fontsize=10)
        ax.set_yticks([])
        ax.tick_params(top=True,bottom=False,labeltop=True,labelbottom=False,length=0,pad=3)
        ax.set_title(f'{STAMPS[p]}  {NAMES[p]}',pad=25,color=TEAL,weight='bold',size=12)
        for q in start[1:-1]:
            ax.axhline(q,color=GOLD,lw=.80)
        if detail:
            for y in range(2,44,2):
                if y not in start:
                    ax.axhline(y,color='#9caa9b',lw=.24)
            ax.add_patch(plt.Rectangle((0,44),8,2,fill=False,lw=1.25,ec=RED,zorder=4))
            if p in (2,3):
                row = 46+(756 if p == 2 else 750)-748
                ax.add_patch(plt.Rectangle((0,row),8,1,fill=False,lw=1.1,ec=RED,zorder=4))
        for sp in ax.spines.values():
            sp.set_color('#87a59c')
        ax.set_xlabel(f'k = {k}',labelpad=2,color=INK,size=11)
        if p==0:
            for j,name in enumerate(names):
                a,b = start[j:j+2]
                yy = (a+b)*.5
                coords = f'{a}–{b-1}'
                if detail:
                    coords = ['704–715','716–731','732–747','1022–1023','748–767'][j]
                if detail and j==3:
                    ax.text(-.26,yy,'SPC',ha='right',va='center',color=RED,weight='bold',fontsize=10)
                elif not detail and j==3:
                    ax.text(-.26,yy,'公共区',ha='right',va='center',color=GOLD,weight='bold')
                else:
                    ax.text(-.27,yy,name+'\n'+coords,ha='right',va='center',
                            color=INK,linespacing=1.4,fontsize=10.5)
    bar = fig.add_axes([.16,.052,.235,.022])
    bar.imshow(np.linspace(0,1,256)[None,:],extent=[0,1,0,1],cmap=MAP,aspect='auto')
    bar.set_axis_off()
    fig.text(.14,.064,'0',ha='right',va='center')
    fig.text(.409,.064,'1',ha='left',va='center')
    note = '红框标明 SPC 两行与 C、D 两帧新写入的公共读槽' if detail else '每一列使用固定量程，五个时刻共用同一色标'
    fig.text(.699,.064,note,ha='center',va='center',color=TEAL,fontsize=10.5)
    save(fig,path)


def timeline(e,picks,path):
    fig,axes = plt.subplots(3,1,figsize=(10.4,5.4),sharex=True)
    fig.subplots_adjust(left=.145,right=.971,bottom=.14,top=.90,hspace=.34)
    t=e[:,1]
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.spines[['left','bottom']].set_color('#a6b8ab')
        ax.grid(axis='y',color='#ccd8ca',lw=.6)
        ax.set_facecolor('#faf8f0')
        ax.tick_params(length=0,pad=6)
        ax.set_xlim(0,t[-1])
        for i,k in enumerate(picks):
            ax.axvline(t[k],color=GOLD if i not in (2,3) else RED,lw=.9,ls='--',alpha=.84)
    y=axes[0]
    y.step(t,e[:,3],label='右侧测量',color=TEAL,lw=1.6,where='post')
    y.step(t,e[:,4],label='左侧测量',color=GOLD,lw=1.4,where='post')
    y.axhline(.63,label='通行阈值',color=RED,ls=':',lw=1.45)
    for i,k in enumerate(picks):
        dx=[0,0,-.08,.08,0][i]
        y.text(t[k]+dx,.90,STAMPS[i],color=GOLD if i not in (2,3) else RED,
               ha='center',weight='bold',fontsize=12)
    y.set(ylim=(.35,.89),yticks=[.45,.63,.83])
    y.set_ylabel('净宽（米）',labelpad=9)
    y.legend(loc='center right',ncol=3,frameon=True,framealpha=.95,fontsize=10,
             handlelength=1.8,columnspacing=1.2)
    y=axes[1]
    y.plot(t+.025,e[:,7],color=TEAL,lw=2.,label='实际速度')
    y.step(t,e[:,9],color=GOLD,ls='--',lw=1.6,where='post',label='运动指令')
    y.set(ylim=(-.05,.63),yticks=[0,.27,.54])
    y.set_ylabel('速度（米/秒）',labelpad=9)
    y.legend(loc='center right',ncol=2,frameon=False,fontsize=10)
    y=axes[2]
    y.step(t,e[:,5],color=TEAL,lw=1.6,where='post')
    y.set(ylim=(-.62,.65),yticks=[-.48,0,.48])
    y.set_ylabel('扫视角（弧度）',labelpad=4)
    for k,name,yy in [(72,'发出询问',-.49),(90,'收到许可',.38)]:
        y.scatter(t[k],e[k,5],color=RED,s=27,zorder=4)
        y.annotate(name,(t[k],e[k,5]),(t[k]+.44,yy),va='center',color=RED,
                   arrowprops={'arrowstyle':'-','color':RED,'lw':.9})
    y.set_xlabel('仿真时间（秒）',labelpad=5)
    y.set_xticks(np.arange(0,4.6,.5))
    save(fig,path)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path,default=DEST)
    opts = cli.parse_args()
    configure()
    opts.out.mkdir(exist_ok=True,parents=True)
    env,obs,_,frames = analyze()
    save_trace(ROOT/'trace.csv',env)
    save_samples(ROOT/'selected_board.csv',obs,frames)
    heatmap(obs,frames,False,opts.out/'workspace.png')
    heatmap(obs,frames,True,opts.out/'blackboard.png')
    timeline(env,frames,opts.out/'robot.png')
