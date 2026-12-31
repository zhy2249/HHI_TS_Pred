from results import *
import shutil
dst=W/'docs/experiments/results/atg_tq4'
for name in 'TQ4-native frames balance points curves RD cover geometry pulses local angular partition programmable ceil ablation spatial transfer verifyBuild tiny decoder time timing srcP1 srcU1'.split():
 ext='.md'if name=='RD'else'.csv'
 shutil.copy2(R/(name+ext),dst/(name.replace('TQ4-','')+ext))
idx=[]
for label,k in cases:
 a,b=paths(label,k)
 if k in keys:
    j=jsonfile(b/'plan.json')
    cfg,seq,raw=j['cfg'],j['seq'],j['raw']
 else:
    j=jsonfile(b/'job.json')
    cfg,seq,raw=j['confighash'],j['seqhash'],j['source']
 idx.append(dict(method=label,case=k,sourceTree='6d0082bf83a83b4e286d80cffacb7cd1a6adaa93',cfg=cfg,sequenceCfg=seq,YUV=raw,archive=sha(W.parent/('TQ4-'+label+'-HHI.zip')),encoder=j.get('program',j.get('encoder')),reference=sha(a/('stream.bin'if k in keys else 'trial.bin'))))
save(dst/'identity.csv',idx)
print(len(idx),len(list(dst.glob('*'))))
