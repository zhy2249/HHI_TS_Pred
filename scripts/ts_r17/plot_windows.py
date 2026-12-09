"""Show interval variation and first-picture sensitivity using only complete joint comparisons."""
import argparse
import csv
import math
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from window_batch import WINDOWS

LABELS={'r17_prefix':'前缀翻转','r17_price':'按价选择','r17_partition':'三槽划分'}


def load(path):
    with path.open() as f:
        rows=[r for r in csv.DictReader(f) if r['anchor']=='current' and r['test'] in LABELS]
    if any(r['status']!='complete' or int(r['imputed_points']) for r in rows):
        raise ValueError('requires complete measured curves')
    return {(r['sequence'],int(r['start']),r['test']):float(r['bd_611_pct']) for r in rows}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--panel',type=Path,default=WINDOWS.parent/'joint_three')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():raise FileExistsError(args.out)
    full=load(args.panel/'windows.csv')
    tail=load(args.panel/'poc_1_31.csv')
    methods=[m for m in LABELS if any(k[2]==m for k in full)]
    clips=[(s,t) for s in ('BasketballPass','BQSquare') for t in (96,352)]
    if len(methods)<2 or full.keys()!=tail.keys() or len(full)!=len(methods)*4:
        raise ValueError('missing joint comparison')
    span=max(abs(v) for v in (*full.values(),*tail.values()))
    limit=max(.01,math.ceil(100*span)/100)
    plt.rcParams.update({'font.family':'Noto Sans CJK SC','axes.unicode_minus':True})
    cmap=LinearSegmentedColormap.from_list('signed',['#08665b','#d1ebe6','#f6f7f7','#f9d8c4','#a83c24'])
    fig,axes=plt.subplots(1,2,figsize=(7.3+2.0*len(methods),5.5),sharey=True)
    fig.subplots_adjust(left=.235,right=.975,top=.71,bottom=.16,wspace=.08)
    fig.text(.025,.904,'R17  ·  不同源区间的 6:1:1 BD-Rate',fontsize=19,weight='bold',color='#162932')
    fig.text(.025,.832,'相对同区间修复版 Current，四个 QP 分量独立积分。负值省码率，正值增加码率。',fontsize=11,color='#364f58')
    for ax,grid,title in zip(axes,(full,tail),('完整 32 帧','同次编码的 POC 1–31')):
        values=[[grid[s,t,m] for m in methods] for s,t in clips]
        values.append([mean(v) for v in zip(*values)])
        ax.imshow(values,cmap=cmap,vmin=-limit,vmax=limit,aspect='auto',interpolation='nearest')
        for i,row in enumerate(values):
            for j,v in enumerate(row):
                label=f'{v:+.4f}%' if abs(v)>=.00005 else '0.0000%'
                ax.text(j,i,label,ha='center',va='center',fontsize=10.5,
                        color='white' if abs(v)>.72*limit else '#152935',weight='bold' if i==4 else 'normal')
        ax.set_xticks(range(len(methods)),[LABELS[m] for m in methods])
        ax.set_yticks(range(5),[f'{s}   {t}–{t+31}' for s,t in clips]+['四区间等权均值'])
        ax.set_title(title,pad=11,fontsize=13,weight='bold')
        ax.tick_params(length=0,pad=8,labelsize=10)
        ax.axhline(3.5,color='#152935',lw=1)
        for y in (.5,1.5,2.5):ax.axhline(y,color='white',lw=1)
        for x in range(len(methods)-1):ax.axvline(x+.5,color='white',lw=1)
        for side in ax.spines.values():side.set_visible(False)
    fig.text(.025,.028,'右图单独汇总后续图像。预测帧仍使用各自码流中的首张重建图像。',fontsize=10,color='#435660')
    fig.savefig(args.out,dpi=160,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    main()
