#!/usr/bin/env python3
"""Run native luma terminal re-selection with decoder syntax and encoder-only ablations and exact-J replay."""
import argparse
import csv
import json
import subprocess
from pathlib import Path
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r52_active import run


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+')
    p.add_argument('--r48',type=int,choices=range(4),default=3);p.add_argument('--frames',type=int,choices=(1,4,32),default=32)
    p.add_argument('--sign-budget',type=int,choices=(0,1),default=0);p.add_argument('--target-policy',type=int,choices=range(5),default=0);p.add_argument('--phase',type=int,choices=(0,1,2),default=0);p.add_argument('--verify-fast',action='store_true');p.add_argument('--refine',type=int,choices=range(4),default=1);p.add_argument('--work',type=Path,default=ROOT/'runs/ts_r54/active')
    p.add_argument('--bin',type=Path,default=ROOT/'build/r54-native/bin');p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);points=[];committed=[];ids=[]
    for n in a.names:
        v=run(n,a.r48,0,a.frames,a.bin.resolve(),a.work.resolve(),a.refine,a.verify_fast,a.phase,a.target_policy,a.sign_budget)
        key=f'h0_m{a.r48}_f{a.frames}';arm=f'r{a.refine}_'+key if a.refine else key;arm=f'p{a.phase}_'+arm if a.phase else arm;arm=f't{a.target_policy}_'+arm if a.target_policy else arm;arm=f'b{a.sign_budget}_'+arm if a.sign_budget else arm;home=a.work/n/('check_'+arm if a.verify_fast else arm);dst=home/v['attempt']
        rows=list(csv.DictReader((dst/'pictures.csv').open()));pairs=[];proposed=selected=0
        for l in (dst/'encode.stderr').read_text().splitlines():
            if l.startswith('R54_COMMIT '):
                poc,s,k,r,d=map(int,l.split()[1:]);committed.append(dict(name=n,poc=poc,status=s,tus=k,delta_frac=r,delta_local_sse=d))
            elif l.startswith('R54_TEST '):
                aa,bb,da,db,h,t=l.split()[1:];num,den=float.fromhex(h).as_integer_ratio()
                pairs.append(' '.join(map(str,[aa,bb,da,db,num,den,t])))
            elif l.startswith('R54_TOTAL '):
                k,t=map(int,l.split()[1:]);proposed+=k;selected+=t
        proof=''
        if a.refine:
            f=dst/'objective_witnesses.txt';publish(f,'\n'.join(pairs)+'\n')
            proof=subprocess.check_output(['lake','env','lean','--run','CheckPairedTerminalRD.lean',str(f.resolve())],cwd=ROOT/'lean',text=True).strip()
        for i in (0,1,9) if a.frames==32 else (0,):
            q=[x for x in rows if int(x['poc'])>=i];b=sum(int(x['anchor_bits']) for x in q)
            r=sum(int(x['delta_R']) for x in q);has=bool(v['anchor_D_lambda'])
            d=sum(float(x['delta_D_equivalent_bits']) for x in q) if has else None
            c=[x for x in committed if x['name']==n and x['poc']>=i]
            points.append(dict(name=n,R48=a.r48,R54=a.refine,**({'sign_budget':a.sign_budget} if a.sign_budget else {}),**({'target':a.target_policy} if a.target_policy else {}),**({'phase':a.phase} if a.phase else {}),frames=a.frames,first_poc=i,anchor_bits=b,delta_R=r,
                actual_D_equivalent_bits=d,J_pct=100*(r+d)/b if has else None,
                **{'delta_SSE_'+s:sum(int(z['SSE_'+s])-int(z['anchor_SSE_'+s]) for z in q) if has else None for s in 'YUV'},
                matched_md5=sum(int(x['same_md5']) for x in q),committed_tested=sum(x['tus'] for x in c if x['status']>=1),
                committed_switched=sum(x['tus'] for x in c if x['status']==2),encoder_user=v['native_user']))
        ids.append(dict(name=n,receipt=sha(home/'ok.json'),lean=proof,all_RDO_tested=proposed,all_RDO_switched=selected))
    write_csv(out/'points.csv',points)
    if committed:write_csv(out/'committed.csv',committed)
    publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
