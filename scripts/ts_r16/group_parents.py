"""Replay the observed Q15 price of both parents at every CG, resetting at each TU."""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from results import QPS, ROOT, pictures, sha, write_csv

def chronological(lines):
    tus,states=[],[]
    current=[]
    total=comp=None
    linked=None
    for line in lines:
        if line.startswith('@R16CGPARENT '):
            idx,n,c=map(int,line.split()[1:])
            if idx==0:
                if current:
                    if len(current)!=total: raise ValueError('incomplete TU')
                    tus.append((comp,current))
                current=[]
                total,comp=n,c
            if n!=total or c!=comp or idx!=len(current) or not 0<=idx<n or c not in (0,1,2):
                raise ValueError(f'invalid group boundary {line}')
            current.append(Counter())
        elif line.startswith('@R16CGSTATE '):
            if linked is not None: raise ValueError('unpaired native state')
            linked=list(map(int,line.split()[1:]))
            states.append('state '+' '.join(map(str,linked)))
        elif line.startswith('@R8PARENT '):
            c,cutoff,n,cur,raw,margin,p17,p11,level,code17,code11,c17,c11=map(int,line.split()[1:])
            different=code17!=code11
            if not current or c!=comp or ((linked is not None)!=different) or (linked and (
                    linked[0]!=cutoff or linked[-7:]!=[level,p17,p11,code17,code11,c17,c11])):
                raise ValueError('state prices or native group mismatch')
            linked=None
            cg=current[-1]
            cg.update(c17=c17,c11=c11,positions=1,different_ranks=int(different))
    if not current or len(current)!=total or linked is not None: raise ValueError('truncated stream')
    tus.append((comp,current))
    return tus,states

def evaluate(tus):
    bycomp=[Counter() for _ in range(3)]
    cases=[]
    for comp,groups in tus:
        agg=bycomp[comp]
        agg['tus']+=1
        agg['multigroup_tus']+=len(groups)>1
        prev=False
        data=[]
        baseline=always=oracle=paid=0
        for g in groups:
            v,w=g['c17'],g['c11']
            agg['positions']+=g['positions']
            agg['different_ranks']+=g['different_ranks']
            agg['active_groups']+=g['positions']>0
            agg['groups']+=1
            agg['use_11']+=prev
            agg['use_11_groups_different_rank']+=prev and g['different_ranks']>0
            agg['use_11_changed_ranks']+=g['different_ranks'] if prev else 0
            agg['use_11_cheaper']+=prev and w<v
            agg['use_11_costlier']+=prev and w>v
            agg['oracle_favors_11']+=w<v
            agg['oracle_favors_17']+=v<w
            baseline+=v
            always+=w
            oracle+=min(v,w)
            paid+=w if prev else v
            data.extend([v,w,int(prev)])
            prev=w<v
        cases.append('tu '+' '.join(map(str,[paid,oracle,baseline,always,len(groups),*data])))
        agg.update(previous_minus_17_q15=paid-baseline,oracle_minus_17_q15=oracle-baseline,
                   always11_minus_17_q15=always-baseline)
    return bycomp,cases

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results',type=Path,required=True)
    p.add_argument('--decoder',type=Path,required=True)
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--previous',type=Path,required=True,help='previous per-stream parent cost identity.json')
    p.add_argument('--previous-raw',type=Path,required=True)
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists(): raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=True)
    orig={(r['sequence'],r['qp']):r for r in json.loads(args.previous.read_text())['streams']}
    with (args.results/'rd_points.csv').open() as f:
        points=[r for r in csv.DictReader(f) if r['mode']=='r8_minimax']
    if set(orig)!={(r['sequence'],int(r['qp'])) for r in points}: raise ValueError('original control point mismatch')
    observations,transcript,records,byseq=[],[],[],{}
    for row in points:
        seq,qp,n=row['sequence'],int(row['qp']),int(row['frames'])
        stem=args.runs/row['result']
        stream,enc=stem.with_suffix('.bin'),stem.with_suffix('.encode.log')
        name=stem.name+'.log'
        old=args.previous_raw/name
        audit=orig[seq,qp]
        if (sha(stream)!=row['stream_sha'] or sha(stream)!=audit['stream_sha256'] or sha(old)!=audit['log_sha256']
                or sha(enc)!=row['encode_log_sha'] or row['status']!='measured'):
            raise ValueError(f'control provenance {stem}')
        path=args.raw/name
        if not path.exists():
            temp=path.with_suffix('.partial')
            with temp.open('w') as file:
                subprocess.run([args.decoder,'-b',stream,'-dph','1','-o',''],stdout=file,stderr=subprocess.STDOUT,
                    check=True,env={**os.environ,'TS_FIXED_PREDICTOR':'r8_minimax','TS_R16_PARENT_COSTS':'1','TS_R16_PARENT_GROUPS':'1'})
            temp.rename(path)
        log=path.read_text()
        if pictures(log,n,True)!=pictures(enc.read_text(),n,False): raise ValueError('native reconstruction')
        lines=log.splitlines()
        native=[s for s in lines if s.startswith('@R8PARENT ')]
        if not native or native!=[s for s in old.read_text().splitlines() if s.startswith('@R8PARENT ')]:
            raise ValueError('old and new observers disagree')
        tus,states=chronological(lines)
        cells,cases=evaluate(tus)
        transcript.extend(states+cases)
        for comp,cell in enumerate(cells):
            records.append(dict(sequence=seq,qp=qp,component='YUV'[comp],**cell))
            byseq.setdefault(seq,Counter()).update(cell)
        observations.append(dict(sequence=seq,qp=qp,frames=n,log_sha256=sha(path),stream_sha256=sha(stream),
                                 old_log_sha256=sha(old),tus=len(tus),regular_nonzeros=len(native),different_ranks=len(states)))
    raw=args.raw/'replay.txt'
    raw.write_text('\n'.join(transcript)+'\n')
    lean=ROOT/'lean'
    env={**os.environ,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}
    mod='TSPred.GroupParents'
    subprocess.run(['lake','build',mod],cwd=lean,env=env,check=True)
    subprocess.run(['lake','env','leanchecker',mod],cwd=lean,env=env,check=True)
    names=['causal','previous_group','reset_and_tie','oracle_le','oracle_le_static','counterexample','price_bound','aggregate_int64']
    with TemporaryDirectory() as temp:
        check=Path(temp)/'Axioms.lean'
        check.write_text('import '+mod+'\n'+''.join('#print axioms TSPred.R8Minimax.GroupParents.'+s+'\n' for s in names))
        axioms=subprocess.check_output(['lake','env','lean',check],cwd=lean,env=env,text=True)
        used={s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',axioms) for s in g.split(',')}
        if not used<={'propext','Classical.choice','Quot.sound'} or not all('.'+s in axioms for s in names):
            raise ValueError('unexpected proof basis')
    cmd=['lake','env','lean','--run','CheckGroupParents.lean']
    with raw.open() as file:
        checked=subprocess.check_output(cmd,cwd=lean,env=env,stdin=file,text=True).strip()
    if not checked.startswith('PASS TU='): raise ValueError(checked)
    for tag,msg in [('tu','CG order or causal price'),('state','live cutoff price')]:
        fields=next(s.split() for s in transcript if s.startswith(tag+' '))
        fields[-1]=str(int(fields[-1])+1)
        bad=subprocess.run(cmd,cwd=lean,env=env,input=' '.join(fields)+'\n',capture_output=True,text=True)
        if bad.returncode==0 or msg not in bad.stderr: raise ValueError('corrupted replay was accepted')
    args.out.mkdir(parents=True)
    write_csv(args.out/'strata.csv',records)
    totals=[]
    for seq,cell in sorted(byseq.items()):
        if {int(r['qp']) for r in points if r['sequence']==seq}!=set(QPS): raise ValueError('incomplete source')
        totals.append(dict(sequence=seq,**cell,**{k.replace('_q15','_estimated_bits'):v/32768
            for k,v in cell.items() if k.endswith('_q15')}))
    write_csv(args.out/'per_sequence.csv',totals)
    (args.out/'identity.json').write_text(json.dumps(dict(scope='frozen q, actual regular cutoff, previous completed CG only',
        decoder_sha256=sha(args.decoder),source_commit='4de26bc',previous_identity_sha256=sha(args.previous),
        transcript_sha256=sha(raw),checked=checked,proofs=axioms.splitlines(),rejected_corruption=['CG choice','CF price'],
        captures=observations),indent=2)+'\n')

if __name__=='__main__':
    main()
