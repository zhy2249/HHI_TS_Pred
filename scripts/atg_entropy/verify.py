"""Verify the archived research runs without running a video codec."""
import argparse
import csv
from hashlib import sha256
from math import log2
from pathlib import Path
import shutil
from struct import unpack

from run import BLIND, BLIND_METHODS, HOLD_METHODS, INPUTS, VALIDATION, check, save


def load(path):
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--export',type=Path)
    args=parser.parse_args()
    src=args.out
    summary=[]
    evidence=[]
    decomposition=[]
    files=[]
    for label,prefix,original,nmethods in [('dev','',INPUTS,26),('review','validation_',VALIDATION,len(HOLD_METHODS)),
                                           ('blind','blind_',BLIND,len(BLIND_METHODS))]:
        files.extend([prefix+'streams.csv',prefix+'substreams.csv'])
        runs,points=(load(src/p) for p in files[-2:])
        check(len(runs)==len(original)*nmethods,'missing run')
        check(len(points)==sum(v[0] for v in original.values())*nmethods,'missing point')
        stop_cost=0.0
        for case,(n,digest) in original.items():
            root=src/case
            traces=[(root/f'{i}.ev').read_bytes() for i in range(n)]
            stop_cost+=sum(log2(unpack('<HHHBB',a[-8:])[2]/2) for a in traces)
            check(len(set(r['profile'] for r in runs if r['case']==case))==nmethods,'duplicate')
            evidence.append(dict(split=label,case=case,input_sha256=digest,frames=n,
                                 total_events=sum(map(len,traces))//8,trace_sha256=sha256(b''.join(traces)).hexdigest()))
            for row in (r for r in runs if r['case']==case):
                profile=row['profile']
                f=root/(profile+'.bin')
                check(f.stat().st_size==int(row['coded']) and sha256(f.read_bytes()).hexdigest()==row['sha256'],'stream changed')
                check(int(row['match_trace'])==int(row['match_md5'])==n,'frame count')
                check(int(row['delta'])==int(row['coded'])-int(row['original'])==
                      int(row['payload_new'])-int(row['payload_old'])+int(row['escape_delta']),'container math')
                matched=[e for e in points if e['case']==case and e['profile']==profile]
                check(sorted(int(e['substream']) for e in matched)==list(range(n)),'lost substream')
                check(sum(int(e['physical']) for e in matched)==8*(int(row['payload_new'])-n),'byte cost')
                for e in matched:
                    i=e['substream']
                    check((root/profile/(i+'.ev')).read_bytes()==traces[int(i)],'recovered event mismatch')
                    if e['allocated']:
                        diff=float(e['frontier'])-float(e['allocated'])-log2(int(e['finalD']))-float(e['loss'])
                        check(abs(diff)<1e-4,'finite-state identity')
                        check(int(e['written'])<=int(e['support']) and int(e['written'])<int(e['physical']),'tail support')
            for i in range(n):
                paired=[p for p in points if p['case']==case and int(p['substream'])==i]
                for law in [True,False]:
                    ideal=[float(p['ideal']) for p in paired if p['profile']!='q15-pool-trm' and (p['profile'].startswith(('eq-','ac32-eq')) if law else
                           p['profile'].startswith(('q15-','ac32-mid','rans32','absorb-linear')) or p['profile']=='ac32')]
                    check(max(ideal)-min(ideal)<1e-7,'model not held fixed')
        for method in dict.fromkeys(row['profile'] for row in runs):
            match=[r for r in runs if r['profile']==method]
            rec=dict(split=label,profile=method)
            for col in ['frames','original','coded','delta','payload_old','payload_new','headers','escape_delta']:
                rec[col]=sum(int(r[col]) for r in match)
            for col in ['bins','packets','ideal','allocated','divergence','raw','back','passive','frontier',
                        'support','written','physical','loss','flipped','terminal','restored']:
                vals=[float(e[col]) for e in points if e['profile']==method and e[col]]
                rec[col]=round(sum(vals),10) if vals else ''
            rec['residual_bits']=round(rec['physical']-rec['ideal'],8)
            summary.append(rec)
        table={r['profile']:r for r in summary if r['split']==label}
        x=table['q15-lift']
        r=table['eq-lift']['ideal']
        parts=dict(law=x['ideal']+stop_cost-r,term=-stop_cost,
                   local=x['allocated']-x['ideal'],transfer=x['loss'],
                   tail=x['written']-x['frontier'],alignment=x['physical']-x['written'],
                   native_closure=r-8*x['payload_old'],profile_flags=8*x['headers'],
                   escape=8*x['escape_delta'])
        check(abs(sum(parts.values())-8*x['delta'])<1e-5,'bit attribution mismatch')
        decomposition.append(dict(split=label,original_bits=8*x['original'],
                                  **{k:round(v,9) for k,v in parts.items()},delta_bits=x['delta']*8))
    save(src/'attribution.csv',decomposition)
    files.append('attribution.csv')
    s1=load(src/'s1.csv')
    for row in s1:
        f=src/(row['sequence']+'.'+row['model']+'.'+row['radix'])
        check(sha256(f.read_bytes()).hexdigest()==row['sha256'],'S1 payload')
        matches=[r for r in s1 if (r['sequence'],r['model'])==(row['sequence'],row['model'])]
        check(len(matches)==2 and abs(float(matches[0]['ideal'])-float(matches[1]['ideal']))<1e-7,'S1 law')
    save(src/'summary.csv',summary)
    save(src/'identity.csv',evidence)
    files.extend(['s1.csv','summary.csv','identity.csv','cost.csv'])
    if args.export:
        args.export.mkdir(exist_ok=True,parents=True)
        for name in files:
            shutil.copyfile(src/name,args.export/name)
    print('checked',len(evidence),'sources',sum(r['frames'] for r in evidence),'source frames',
          sum(r['frames'] for r in summary),'decoded frames',sum(r['total_events'] for r in evidence),'events')


if __name__=='__main__':
    main()
