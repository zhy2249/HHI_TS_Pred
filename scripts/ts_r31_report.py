#!/usr/bin/env python3
"""Compare independent centroid measurements and price actual picture signalling where encoder lambda exists."""
import argparse,csv,json,math
from pathlib import Path
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha


def arm(root):
    done=json.loads((root/'ok.json').read_text());where=root/done['attempt']
    for n,h in done['outputs'].items():
        if sha(where/n)!=h:raise ValueError(f'changed measurement {where/n}')
    return done,where


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--raw',type=Path,default=ROOT/'runs/ts_r31/windows')
    p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    pics=[];sums=[];signatures=[]
    for case in sorted(args.raw.glob('*')):
        if not (case/'decode/ok.json').exists():continue
        d,dw=arm(case/'decode')
        ff=list(csv.DictReader((dw/'frames.csv').open()));cc=list(csv.DictReader((dw/'classes.csv').open()))
        lam={}
        if (case/'encode/ok.json').exists():
            e,ew=arm(case/'encode')
            if any((dw/n).read_bytes()!=(ew/n).read_bytes() for n in ('frames.csv','classes.csv')):
                raise ValueError(f'encoder vs decoder sample state differs {case.name}')
            lam={int(r['poc']):[float.fromhex(r[k]) for k in 'YUV'] for r in csv.DictReader((ew/'lambda.csv').open())}
            if len(lam)!=32 or any(not math.isfinite(v) or v<=0 for a in lam.values() for v in a):raise ValueError('invalid encoder lambda')
        for scope in ('ts','dc','both'):
            payload=20 if scope=='both' else 10;rows=[]
            for i in range(32):
                selected=[r for r in cc if int(r['poc'])==i and (scope=='both' or (int(r['cls'])>=6)==(scope=='ts'))]
                delta=[0,0,0];offsets=[]
                for r in selected:
                    m,plus=int(r['minus']),int(r['plus']);best=min(0,m,plus)
                    v=-1 if best<0 and m==best else 1 if best<0 else 0
                    offsets.append(str(v));delta[int(r['cls'])//2%3]+=best
                saved=-sum(v/l for v,l in zip(delta,lam[i])) if lam else None
                on=saved>payload if lam else None
                orig=[int(next(r['sse'] for r in ff if int(r['poc'])==i and int(r['component'])==c)) for c in range(3)]
                row=dict(case=case.name,poc=i,scope=scope,anchor_Y=orig[0],anchor_U=orig[1],anchor_V=orig[2],
                         oracle_delta_Y=delta[0],oracle_delta_U=delta[1],oracle_delta_V=delta[2],
                         oracle_offsets='/'.join(offsets),has_lambda=bool(lam),active=on,
                         lambda_Y=lam[i][0] if lam else None,lambda_U=lam[i][1] if lam else None,lambda_V=lam[i][2] if lam else None,
                         local_J_equiv_bits=1+(payload-saved if on else 0) if lam else None)
                rows.append(row);pics.append(row)
            s=dict(case=case.name,scope=scope,has_lambda=bool(lam),active_pictures=sum(bool(x['active']) for x in rows) if lam else None,
                   local_J_equiv_bits=sum(x['local_J_equiv_bits'] for x in rows) if lam else None)
            for c in 'YUV':
                orig=sum(r['anchor_'+c] for r in rows);de=sum(r['oracle_delta_'+c] for r in rows)
                s['oracle_sse_pct_'+c]=100*de/orig
            sums.append(s)
        signatures.append(dict(case=case.name,decode_receipt=sha(case/'decode/ok.json'),encode_receipt=sha(case/'encode/ok.json') if lam else None,
             lean=d['lean'],early_late_mismatch=d['early_late_mismatch']))
    args.out.mkdir(exist_ok=True,parents=True)
    write_csv(args.out/'pictures.csv',pics);write_csv(args.out/'points.csv',sums);publish(args.out/'identity.json',json.dumps(signatures,indent=2)+'\n')


if __name__=='__main__':main()
