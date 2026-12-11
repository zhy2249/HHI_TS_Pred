#!/usr/bin/env python3
"""Validate the fixed-reconstruction J/byte/PCHIP bridge using real four-QP anchor windows."""
import argparse,csv,json,math,struct,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_fixed_analyze import bd_rate,pchip_integral
from ts_r20_results import read_arm,publish,write_csv
from ts_r20_window import ROOT,sha
from ts_wire_replay import run_case


def value(h):return struct.unpack('>d',int(h,16).to_bytes(8,'big'))[0]
def groups(poc):return ('initial',poc) if poc<9 else ('steady',(poc-1)%8)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',nargs=4,type=Path)
    p.add_argument('--probe',required=True,type=Path);p.add_argument('--decoder',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    args=p.parse_args();w=args.probe.resolve();out=args.out;out.mkdir(parents=True,exist_ok=True)
    data=[];identities=[];checks=[];curves={}
    starts=set();names=set()
    for case in args.cases:
        ref,rp=read_arm(case.resolve(),'reference');s=ref['signature'];starts.add(s['start']);names.add(s['sequence'])
        run_case(w,out,case,args.decoder.resolve())
        _,rd=check_log(rp/'encode.log',32,False,False)
        table=list(csv.DictReader((w/case.name/'m3_picture_bits.csv').open()))
        cfg=next(Path(n) for n in s['identity'] if n.endswith('/'+s['sequence']+'.cfg'))
        frames=int(next(z.split(':',1)[1].split('#')[0] for z in cfg.read_text().splitlines() if z.startswith('FramesToBeEncoded')))
        for horizon,n in [('observed',32),('stratified_projection',frames)]:
            target=[groups(i) for i in range(n)]; strata={}
            for r in table:strata.setdefault(groups(int(r['poc'])),[]).append(r)
            a=b=0.;q=[0.,0.,0.]
            for key,rows in strata.items():
                copies=target.count(key)/len(rows)
                for r in rows:
                    i=int(r['poc']);a+=copies*int(r['anchor_bits']);b+=copies*int(r['test_bits'])
                    for c in range(3):q[c]+=copies*value(rd[i][1+c])
            q=[v/n for v in q]
            data.append(dict(horizon=horizon,qp=s['qp'],frames=n,anchor_bits=a,test_bits=b,delta_pct=100*(b/a-1),
                             Y=q[0],U=q[1],V=q[2]))
            curves.setdefault(horizon,[]).append((q,a,b))
        identities.append(dict(case=case.name,stream=sha(rp/'stream.bin'),decoded_recode=sha(w/case.name/'wire_m3.bin')))
    if len(starts)!=1 or len(names)!=1 or {r['qp'] for r in data}!={22,27,32,37}:raise ValueError('unmatched sequence/interval/QP')
    summary=[]
    for label,knots in curves.items():
        vals=[]
        for c in range(3):
            v=sorted((q[c],a,b) for q,a,b in knots);x,a,b=zip(*v);ay=list(map(math.log,a));by=list(map(math.log,b))
            measure=bd_rate(list(zip(x,a)),list(zip(x,b)))[0]
            diff=(pchip_integral(x,by,x[0],x[-1])-pchip_integral(x,ay,x[0],x[-1]))/(x[-1]-x[0])
            if abs(math.expm1(diff)*100-measure)>1e-8:raise ValueError('project curve mismatch')
            checks.append(' '.join(str(an) for z in (*x,*ay,*by,diff) for an in z.as_integer_ratio()))
            vals.append(measure)
        summary.append(dict(horizon=label,Y=vals[0],U=vals[1],V=vals[2],weighted=(6*vals[0]+vals[1]+vals[2])/8))
    wf=out/'rational_inputs.txt';publish(wf,'\n'.join(checks)+'\n')
    lean=subprocess.check_output(['lake','env','lean','--run','CheckFixedQuality.lean',str(wf.resolve())],cwd=ROOT/'lean',text=True).strip()
    write_csv(out/'knots.csv',data);write_csv(out/'integral.csv',summary)
    publish(out/'identity.json',json.dumps(dict(scope='numeric transfer check on 32-frame fixed-decision entropy streams; not a full-frame BD result',
       lean=lean,program=sha(args.decoder),source=identities),indent=2)+'\n')


if __name__=='__main__':main()
