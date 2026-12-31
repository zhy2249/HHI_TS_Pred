"""Matched-window estimates for LB_HIGH only. Extrapolations never enter the measured catalog."""
import argparse
import csv
import math
from pathlib import Path
from statistics import mean,median
import struct
import numpy as np
from report import ts
from evaluate import observations,check,sha,save,QPS,RUN,DEFAULT
from ce import CE
from jcost import rows

N={'BasketballDrill':500,'BQMall':600,'PartyScene':500,'RaceHorsesC':300,
   'FourPeople':600,'Johnny':600,'KristenAndSara':600}
def pct(v):return 100*(v[1]/v[0]-1)
def extend(x,total,start=8):
    # Keep the measured 32. Give each complete 8-position phase in the selected tail equal weight.
    check(len(x)==32 and 0<start<32 and total>=32,'prediction')
    return x.sum(axis=0)+(total-32)*x[start:].mean(axis=0)

def calibration(run,dest):
    root=run/'verified/archive/d4'
    out=[]
    for key in ('BQMall_s256_q32_f64','FourPeople_s352_q37_f64','full_BQMall_q32_p96','full_BQMall_q37_p160'):
        obs=rows(root/key/'detail.csv')
        if key.endswith('_f64'):
            check(obs[:32]==rows(root/key[:-4]/'detail.csv'),'prefix equivalence')
            for i in range(32):
                check(sha(root/key/'captured'/f'{i}.rbsp')==sha(root/key[:-4]/'captured'/f'{i}.rbsp'),'prefix byte mismatch')
        x=np.array([[int(t[k]) for k in ['bits0','bitst']] for t in obs])
        for n in range(64,len(obs)+1,32):
            original=pct(x[:32].sum(0))
            measured=pct(x[:n].sum(0))
            row=dict(case=key,observed_frames=n,first32_pct=original,actual_pct=measured,flat_error_pp=original-measured)
            for s in (1,8,16,24):
                val=pct(extend(x[:32],n,s))
                row[f'predict{s}_pct']=val
                row[f'error{s}_pp']=val-measured
            out.append(row)
    save(dest/'validation.csv',out)
    last=[r for r in out if r['observed_frames']==int(r['case'].split('_')[-1][1:])]
    print('validation (four endpoints only)',[(k,round(mean(abs(t[k]) for t in last),5)) for k in last[0] if 'error' in k])

def series(run,ref,p):
    records=run/p['test_source']
    path=records.parent
    log=(ref if p['reuse']=='True' else run)/p['anchor_source']
    f,_,_=observations(log,32)
    pts=rows(path/'detail.csv')
    check([int(v['poc']) for v in pts]==list(range(32)),log)
    def double(h):return struct.unpack('>d',bytes.fromhex(h.zfill(16)))[0]
    return np.array([[int(u['bits0']),int(u['bitst']),*map(double,t[3:6])] for u,t in zip(pts,f)])

def integrate(data):
    res=ts.sequence_result(data)
    check(res['status']=='complete',res)
    return {k:res[k] for k in ts.BD}

def point(q,totals,n,fps):
    return dict(qp=q,status='measured',anchor_record_status='pass',test_record_status='pass',
                anchor_rate_kbps=totals[0]*fps/n/1000,test_rate_kbps=totals[1]*fps/n/1000,
                **{side+'_psnr_'+c+'_db':totals[2+j]/n for side in ('anchor','test') for j,c in enumerate('yuv')})

def main(a):
    out=a.dest
    out.mkdir(parents=True,exist_ok=True)
    calibration(a.run,out)
    data=rows(a.report/'CE_points.csv')
    measured=rows(a.report/'CE_curves.csv')
    curves=[]
    points=[]
    for seq,(cls,early,late) in CE.items():
        for tag,start in (('A',early),('B',late)):
            sample={int(p['qp']):p for p in data if p['sequence']==seq and int(p['skip'])==start}
            if len(sample)!=4:
                if a.partial:continue
                raise ValueError('missing '+seq+tag)
            series_by_q={q:series(a.run,a.inbox,sample[q]) for q in QPS}
            ref=next(item for item in measured if item['sequence']==seq and item['cohort']=='CE-'+tag and item['rate_basis']=='HHI')
            for method,cut in [('short',None),('inter1',1),('inter8',8),('inter16',16),('inter24',24)]:
                specs=[]
                meta=dict(sequence=seq,cls=cls,window=tag,skip=start,scenario=method)
                for q,x in series_by_q.items():
                    fps=int(sample[q]['fps'])
                    n=32 if cut is None else N[seq]
                    y=x.sum(axis=0) if cut is None else extend(x,n,cut)
                    specs.append(point(q,y,n,fps))
                    if method in ('short','inter8'):
                        points.append(dict(**meta,qp=q,assumed_frames=n,fps=fps,bits0=y[0],bitst=y[1],rate_pct=pct(y),
                                           first_share_pct=100*x[0,0]/x[:,0].sum(),first_rate_pct=pct(x[0]),
                                           inter_rate_pct=pct(x[1:].sum(axis=0)),tail_rate_pct=pct(x[8:].sum(axis=0)),
                                           tail_bits0=x[8:,0].sum(),tail_bitst=x[8:,1].sum(),
                                           tail_psnr_y=x[8:,2].mean(),tail_psnr_u=x[8:,3].mean(),tail_psnr_v=x[8:,4].mean()))
                z=integrate(specs)
                if cut is None:check(max(abs(z[k]-float(ref[k])) for k in ts.BD)<1e-8,'measured curve drift')
                curves.append(dict(**meta,**z))
    if not curves:return
    save(out/'scenarios.csv',curves)
    save(out/'tails.csv',points)
    if a.partial:return
    averaged=[]
    rng=np.random.default_rng(26620261214)
    for method in ('short','inter1','inter8','inter16','inter24'):
        scores={(v['sequence'],v['window']):v for v in curves if v['scenario']==method}
        groups=['C','E','CE']
        for subset in [*CE,*groups]:
            seqs=[s for s,(c,*_) in CE.items() if c in subset] if subset in groups else [subset]
            values=lambda tag,k:[scores[s,tag][k] for s in seqs]
            va,vb=[values(t,ts.BD[3]) for t in ['A','B']]
            mids=[(a+b)/2 for a,b in zip(va,vb)]
            lo=hi=lowloo=hiloo=''
            if len(seqs)>1:
                # Keep C/E counts fixed, resample whole sequences within class then resample paired windows.
                # Each window contributes one intact four-QP curve, never independent frames or components.
                draws=[]
                for c in 'CE':
                    arr=np.array([[a,b] for a,b,s in zip(va,vb,seqs) if CE[s][0]==c])
                    if not len(arr):continue
                    index=rng.integers(0,len(arr),(20000,len(arr),1))
                    w=rng.integers(0,2,(20000,len(arr),2))
                    draws.append(arr[index,w].mean(axis=2))
                lo,hi=np.quantile(np.concatenate(draws,axis=1).mean(axis=1),[.025,.975])
                loo=[mean(mids[:i]+mids[i+1:]) for i in range(len(mids))]
                lowloo,hiloo=min(loo),max(loo)
            row=dict(scenario=method,subset=subset,n=len(seqs),**{k:mean(values('A',k)+values('B',k)) for k in ts.BD},
                     A=mean(va),B=mean(vb),low_window=mean(min(x,y) for x,y in zip(va,vb)),
                     high_window=mean(max(x,y) for x,y in zip(va,vb)),low_loo=lowloo,high_loo=hiloo,
                     resample025=lo,resample975=hi)
            averaged.append(row)
            if subset in groups:print(method,subset,round(row[ts.BD[3]],6),round(lo,6),round(hi,6))
    save(out/'estimates.csv',averaged)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--inbox',type=Path,default=DEFAULT)
    p.add_argument('--report',type=Path,required=True)
    p.add_argument('--dest',type=Path,required=True)
    p.add_argument('--partial',action='store_true')
    main(p.parse_args())
