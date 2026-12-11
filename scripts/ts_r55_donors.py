#!/usr/bin/env python3
"""Count and sample reversible parity-changing, state-neutral exchanges from real decoded coefficient groups."""
import argparse
import gzip
import json
import subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r46_boundary import build_decoder


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not (w/'DecoderApp').exists():build_decoder(a.build.resolve(),w,['TS_R55_DONORS'])
    points=[];details=[];ids=[]
    for n in a.names:
        _,ref=read_arm(folder(n),'reference');dest=w/n;dest.mkdir(exist_ok=True);doc=dest/'decode.log'
        with doc.open('w') as o:
            result=subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=o,stderr=subprocess.PIPE,text=True,check=True)
        md,rd=check_log(ref/'encode.log',32,False,False)
        if md!=check_log(doc,32,True,True)[0]:raise ValueError('unchanged sampled original')
        pop=[];pairs=[];cert=[]
        for ln in result.stderr.splitlines():
            if ln.startswith('R55_P '):
                i,c,m,pred,exc,total,eligible,k,price,allprice=map(int,ln[6:].split())
                pop.append(dict(name=n,poc=i,component=c,dq=m,pred=pred,exception=exc,scope=total,eligible=eligible,pairs=k,paid=price,all_paid=allprice))
            elif ln.startswith('R55_C '):pairs.append(ln[6:])
            elif ln.startswith('R55_V '):cert.append(ln[6:])
        details.extend(pop)
        for first in (0,1):
            den=sum(int(x[0]) for i,x in rd.items() if i>=first);z=[x for x in pop if x['poc']>=first]
            v={k:sum(x[k] for x in z) for k in ('scope','eligible','pairs','paid','all_paid')}
            points.append(dict(name=n,first_poc=first,**v,already_matching=sum(x['eligible'] for x in z if not x['exception']),
                picture_bits=den,all_sign_pct=100*v['paid']/32768/den))
        f=dest/'states.txt';publish(f,'\n'.join(cert)+'\n');lean=subprocess.check_output(['lake','env','lean','--run','CheckPairedParityRepair.lean',str(f)],cwd=ROOT/'lean',text=True).strip()
        pp=dest/'donors.txt.gz';data=gzip.compress(('\n'.join(pairs)+'\n').encode(),mtime=0)
        if pp.exists() and pp.read_bytes()!=data:raise ValueError('changed uniform donor sample')
        pp.write_bytes(data);ids.append(dict(name=n,stream=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),sample=sha(pp),sample_tus=len(pairs),lean=lean))
    write_csv(out/'pictures.csv',details);write_csv(out/'points.csv',points);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
