"""Compare the R18-3 local objective on all search entries and on the Current Writer subset."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
import numpy as np

DATA=Path(__file__).resolve().parents[2]/'docs/experiments/results/r18_lattice'
CLIPS=[('BasketballPass',96),('BasketballPass',352),('BQSquare',96),('BQSquare',352),
       ('RaceHorses',160),('BlowingBubbles',256)]


def load(folder):
    with (folder/'identity.json').open() as f:
        meta=json.load(f)
    issued=folder/'final_writer'
    if not json.loads((issued/'identity.json').read_text())['complete_ownership']:
        raise ValueError('incomplete final TU coverage')
    def rows(path):
        with path.open() as f:
            return {(r['sequence'],int(r['start']),int(r['qp'])):r for r in csv.DictReader(f)
                    if r['method']=='r18_children' and r.get('slice_type','all')=='all'}
    all_entries=rows(folder/'windows.csv')
    final=rows(issued/'points.csv')
    if (all_entries.keys()!=final.keys() or len(final)!=meta['programs'] or
            sum(int(r['trials']) for r in all_entries.values())!=meta['owner_entries']):
        raise ValueError('unmatched measurements')
    return {k:(float(r['best_delta_pct']),float(final[k]['effective_j_pct']),int(final[k]['tus']))
            for k,r in all_entries.items()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dev',type=Path,default=DATA/'selected16')
    parser.add_argument('--holdout',type=Path,default=DATA/'holdout4')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if args.out.exists():
        parser.error('use a new output')
    dev,holdout=load(args.dev),load(args.holdout)
    if (set(k[:2] for k in dev)!=set(CLIPS[:4]) or
            set(k[:2] for k in holdout)!=set(CLIPS[4:]) or dev.keys()&holdout.keys()):
        raise ValueError('development and held-out clips must be disjoint')
    points={**dev,**holdout}
    qps=sorted({q for _,_,q in points})
    data=np.array([[points.get((s,t,q),(np.nan,np.nan,0)) for q in qps] for s,t in CLIPS])
    limit=max(0.01,float(np.nanmax(np.abs(data[:,:,:2]))))
    cmap=LinearSegmentedColormap.from_list('changes',['#085d56','#b8e3da','#f8f7f1','#ffcaac','#963728'])
    cmap.set_bad('#f0f3f5')
    norm=TwoSlopeNorm(vmin=-limit,vcenter=0,vmax=limit)
    plt.rcParams.update({'font.family':'Noto Sans CJK SC','axes.unicode_minus':True})
    fig,axes=plt.subplots(1,2,figsize=(13.7,5.6))
    fig.subplots_adjust(top=.756,bottom=.16,left=.207,right=.98,wspace=.1)
    fig.text(.028,.914,'计入后继幅度后的亮度 TS 局部代价',size=18,weight='bold',color='#142b39')
    fig.text(.028,.846,'相对同一入口的 Current，负值表示计入已测变换后 J 降低。每个点为连续 32 帧。',size=11,color='#425562')
    for k,(ax,title) in enumerate(zip(axes,('全部合格试算','Current 最终写入的 TS 块'))):
        ax.imshow(data[:,:,k],cmap=cmap,norm=norm,aspect='auto',interpolation='nearest')
        ax.set_title(title,pad=12,fontsize=13,weight='bold')
        ax.set_xticks(range(len(qps)),[f'QP{q}' for q in qps])
        ax.set_yticks(range(len(CLIPS)),[f'{s}   {t}–{t+31}' for s,t in CLIPS] if k==0 else [])
        ax.tick_params(length=0,labelsize=10,pad=9)
        for i in range(len(CLIPS)):
            for j in range(len(qps)):
                x=data[i,j,k]
                label='—' if np.isnan(x) else (f'{x:+.4f}%' if abs(x)>.00005 else '0.0000%')
                if k and not np.isnan(x):
                    label+=f'\n{int(data[i,j,2]):,} 块'
                ax.text(j,i,label,va='center',ha='center',color='white' if abs(x)>.74*limit else '#19343d',
                        fontsize=9.5,linespacing=1.15)
        for i in range(1,len(CLIPS)):
            ax.axhline(i-.5,color='#294655' if i==4 else 'white',lw=1.3)
        for j in range(1,len(qps)):
            ax.axvline(j-.5,color='white',lw=1)
        for edge in ax.spines.values():
            edge.set_visible(False)
    missing='横杠表示未测。' if np.isnan(data[:,:,0]).any() else ''
    fig.text(.028,.033,f'横线下为独立素材。{missing}实际写出的码流均为 Current，表内百分比衡量局部 J。',size=10,color='#425562')
    fig.savefig(args.out,dpi=150,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    main()
