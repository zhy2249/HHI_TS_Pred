"""Measure the lookahead bound after a TU first observes a non-tied parent price."""
import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from results import ROOT, sha, write_csv

def measure(line):
    initial,oracle,baseline,always,n,*values=map(int,line.split()[1:])
    if n<1 or len(values)!=3*n: raise ValueError('incomplete group capture')
    seen=remember=False
    lower=sticky=changed=opportunities=total17=total11=best=0
    cost_pairs=[]
    for i in range(n):
        a,b,old=values[3*i:3*i+3]
        if not seen and old!=0: raise ValueError('observed switch before any price disagreement')
        total17+=a
        total11+=b
        best+=min(a,b)
        sticky+=b if remember else a
        lower+=min(a,b) if seen else a
        changed+=remember and a!=b
        opportunities+=seen and a!=b
        if a!=b: remember=b<a
        seen|=a!=b
        cost_pairs.extend([a,b])
    if (total17,total11,best)!=(baseline,always,oracle) or not oracle<=lower<=min(sticky,initial):
        raise ValueError('price decomposition')
    stats=Counter(tus=1,groups=n,informative_tus=int(seen),tus_with_later_difference=int(opportunities>0),
        later_different_groups=opportunities,sticky_switched_different_groups=changed,
        sticky_minus_17_q15=sticky-baseline,bound_minus_17_q15=lower-baseline,
        oracle_minus_17_q15=oracle-baseline,previous_minus_17_q15=initial-baseline)
    return stats,' '.join(map(str,[sticky,lower,n,*cost_pairs]))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--transcript',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    report=json.loads(args.source.read_text())
    if args.out.exists() or sha(args.transcript)!=report['transcript_sha256']: raise ValueError('wrong capture or destination')
    rows=[s for s in args.transcript.read_text().splitlines() if s.startswith('tu ')]
    offset=0
    totals=defaultdict(Counter)
    points,checked=[],[]
    for stream in report['captures']:
        end=offset+stream['tus']
        counts=Counter()
        for row in rows[offset:end]:
            values,line=measure(row)
            counts.update(values)
            checked.append(line)
        if counts['tus']!=stream['tus']: raise ValueError('mismatched sequence/TU count')
        seq=stream['sequence']
        points.append(dict(sequence=seq,qp=stream['qp'],**counts))
        totals[seq].update(counts)
        offset=end
    if offset!=len(rows): raise ValueError('extra TUs')
    cmd=['lake','env','lean','--run','CheckGroupMemory.lean']
    env={**os.environ,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}
    lean=ROOT/'lean'
    subprocess.run(['lake','build','TSPred.GroupParents'],cwd=lean,env=env,check=True)
    subprocess.run(['lake','env','leanchecker','TSPred.GroupParents'],cwd=lean,env=env,check=True)
    with TemporaryDirectory() as t:
        file=Path(t)/'Audit.lean'
        names=['history_bound','remember_bound','previous_bound','hindsight_le_history']
        file.write_text('import TSPred.GroupParents\n'+''.join('#print axioms TSPred.R8Minimax.GroupParents.'+n+'\n' for n in names))
        axioms=subprocess.check_output(['lake','env','lean',file],cwd=lean,env=env,text=True)
        used={x.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',axioms) for x in g.split(',')}
        if not used<={'propext','Classical.choice','Quot.sound'} or not all('.'+n in axioms for n in names):
            raise ValueError('unverified dependency')
    passed=subprocess.check_output(cmd,cwd=lean,env=env,input='\n'.join(checked)+'\n',text=True).strip()
    altered=checked[0].split()
    altered[1]=str(int(altered[1])+1)
    bad=subprocess.run(cmd,cwd=lean,env=env,input=' '.join(altered)+'\n',text=True,capture_output=True)
    if bad.returncode==0 or 'information bound' not in bad.stderr: raise ValueError('corrupted bound accepted')
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',points)
    write_csv(args.out/'per_sequence.csv',[dict(sequence=s,**cell,**{k.replace('_q15','_estimated_bits'):v/32768 for k,v in cell.items() if k.endswith('_q15')})
        for s,cell in sorted(totals.items())])
    (args.out/'identity.json').write_text(json.dumps(dict(scope='prior informative CG, frozen ranks and entry prices',
        checked=passed,proofs=axioms.splitlines(),capture_sha256=sha(args.source),transcript_sha256=sha(args.transcript),
        corrupted_bound_rejected=True),indent=2)+'\n')

if __name__=='__main__':
    main()
