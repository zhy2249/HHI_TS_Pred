"""Render descriptive cross-anchor changes from the audited derived tables."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

ROOT=Path(__file__).resolve().parent
data=pd.read_csv(ROOT/'old_new_paired_sequences.csv')
methods=['Fixed-NoPred','R6-2','R13-1','R3-1','R3-2']
seqs=['PartyScene','Johnny','FourPeople','KristenAndSara','RaceHorsesC','BQMall','BasketballDrill']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(10.6,6.8))
fig.subplots_adjust(left=.23,right=.88,top=.85,bottom=.17)
matrix=data.pivot(index='sequence',columns='method',values='shift').loc[seqs,methods].to_numpy()
im=ax.imshow(matrix,cmap='RdBu_r',norm=TwoSlopeNorm(vmin=-.56,vcenter=0,vmax=.56),aspect='auto')
ax.set_xticks(range(5),['NoPred','R6-2','R13-1','R3-1','R3-2'])
ax.set_yticks(range(7),seqs)
ax.tick_params(length=0,pad=10)
for i in range(7):
    for j in range(5):
        ax.text(j,i,f'{matrix[i,j]:+.3f}',ha='center',va='center',fontsize=12,color='white' if abs(matrix[i,j])>.34 else '#1f2937')
fig.suptitle('Change in method BD-rate after the anchor repair',x=.025,y=.975,ha='left',fontweight='bold',fontsize=15)
fig.text(.025,.92,'Each method is compared with its own version of Current. Values are percentage points.',fontsize=10,color='#475569')
cb=fig.colorbar(im,ax=ax,shrink=.84,pad=.03)
cb.set_label('New BD-rate minus old BD-rate (pp)')
fig.text(.025,.035,'Blue: stronger relative gain. Red: weaker relative gain. Changes are not causal bug-effect estimates.\nData snapshot: HHI_TS_Pred 1bdfd470 | LB CE, QP 22/27/32/37, Y:U:V = 6:1:1.',fontsize=9,color='#475569')
fig.savefig(ROOT/'sequence_shift_heatmap.png',dpi=180,bbox_inches='tight',facecolor='white')
plt.close(fig)

s=pd.read_csv(ROOT/'complete_method_summary.csv').set_index('method').loc[methods]
fig,ax=plt.subplots(figsize=(9.2,4.8),layout='constrained')
y=np.arange(len(methods))
for i,(_,row) in enumerate(s.iterrows()):ax.plot([row.old_ce,row.new_ce],[i,i],color='#aeb8c5',lw=2,zorder=1)
ax.scatter(s.old_ce,y,color='#64748b',s=80,label='Old anchor experiment',zorder=2)
ax.scatter(s.new_ce,y,color='#096c79',s=80,marker='D',label='Repaired anchor experiment',zorder=3)
ax.axvline(0,color='#475569',lw=1)
ax.axvline(-.14285714,color='#a44733',lw=1,ls='--')
ax.text(-.14285714,4.65,'CE needed if B = -0.04%',ha='left',color='#a44733',fontsize=9)
ax.set_yticks(y,['NoPred','R6-2','R13-1','R3-1','R3-2']);ax.invert_yaxis()
ax.set_xlim(-.16,.085);ax.set_xlabel('CE BD-rate (%) | Lower is better')
ax.set_title('The old CE ranking did not reproduce',loc='left',fontsize=15,fontweight='bold',pad=18)
ax.grid(axis='x',alpha=.18);ax.legend(loc='upper right',frameon=False,fontsize=10)
fig.savefig(ROOT/'complete_method_comparison.png',dpi=180,bbox_inches='tight',facecolor='white')
plt.close(fig)
