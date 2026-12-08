"""Plot component BD-rates for the frozen median, retaining the scope of each curve."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from results import ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results',type=Path,default=ROOT/'docs/experiments/results/r16_spatial')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    data = []
    for stage, label in [('prefix3','selection, 3 frames'),('transfer3','independent, 3 frames'),
                         ('lb150','independent, 150 frames'),('bubbles250','independent, 250 frames')]:
        with (args.results/stage/'sequence_bdrate.csv').open() as f:
            rows = [r for r in csv.DictReader(f) if r['anchor']=='current' and r['test']=='r16_median']
        if not rows or any(r['status']!='complete' for r in rows):
            raise ValueError(f'incomplete stage {stage}')
        data.extend((r,label) for r in rows)
    if args.out.exists():
        raise FileExistsError(args.out)
    fig, ax = plt.subplots(figsize=(9,4.4),layout='constrained')
    style = [('y','Y','o','#394753',-.18),('u','U','s','#b45309',-.06),
             ('v','V','^','#2866a5',.06),('611','6:1:1','D','#166856',.18)]
    for key,name,marker,color,shift in style:
        ax.scatter([float(r[f'bd_{key}_pct']) for r,_ in data],
                   [i+shift for i in range(len(data))],s=38,marker=marker,c=color,label=name,zorder=3)
    ax.axvline(0,color='#283441',lw=1.0)
    for y in (1.5,3.5):
        ax.axhline(y,lw=.7,color='#b8bfc5',ls='--')
    ax.set_yticks(range(len(data)),[f"{r['sequence']}\n{scope}" for r,scope in data],fontsize=9)
    ax.set_ylim(len(data)-.55,-.55)
    ax.grid(axis='x',alpha=.16)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_: f'{x:g}%'))
    ax.set_xlabel('BD-rate relative to repaired Current')
    ax.set_title('TS median amplitude prediction',loc='left',weight='bold')
    ax.legend(loc='lower right',ncols=4,frameon=False)
    ax.spines[['top','right','left']].set_visible(False)
    ax.tick_params(axis='y',length=0,pad=7)
    fig.savefig(args.out,dpi=170,facecolor='white')
    plt.close(fig)

if __name__ == '__main__':
    main()
