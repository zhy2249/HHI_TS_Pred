"""Round-trip native TS remainder codewords and measure fixed-q code-length policies."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from compile_unit import compiler_for
from rice_tail import events, lean_environment
from results import ROOT, sha, write_csv

POLICIES = ('parent','lower','adaptive','bypass_up','regular_down')
SOURCE = Path(__file__).with_name('rice_code_probe.cpp').resolve()


def build(args):
    dst = args.raw.resolve()
    dst.mkdir(parents=True,exist_ok=False)
    lib=args.build.resolve()/'lib'
    libs=[lib/f'lib{name}Lib.a' for name in ('Encoder','Decoder','Common')]
    cwd,compiler=compiler_for(args.build.resolve(),ROOT/'source/Lib/EncoderLib/BinEncoder.cpp')
    subprocess.run([*compiler,SOURCE,'-o',dst/'RiceCodeProbe',*libs],cwd=cwd,check=True)
    (dst/'build.json').write_text(json.dumps(dict(source_sha256=sha(SOURCE),binary_sha256=sha(dst/'RiceCodeProbe'),
        libraries={p.name:sha(p) for p in libs}),indent=2)+'\n')


def check(exe, lean_cmd, inputs, count, negative=False):
    output=subprocess.run([exe],input='\n'.join(inputs)+'\n',text=True,check=True,capture_output=True)
    rows=output.stdout.splitlines()
    packages=[v.split() for v in rows if v.startswith('packed ')]
    if [int(p[1]) for p in packages]!=list(range(len(POLICIES))) or any(int(p[2])<2 for p in packages):
        raise ValueError('five actual CABAC packages required')
    records=[v for v in rows if not v.startswith('packed ')]
    group_count=sum(r.startswith('g ') for r in inputs)
    observed=[r for r in records if r.startswith('r ')]
    if len(observed)!=count or len(inputs)!=len(records):
        raise ValueError('incomplete round trip')
    # The native package decoder reads its symbols before comparing to source.
    # Also bind each emitted record to its immutable parent EP trace.
    for source,result in zip(inputs,records):
        if source.startswith('g '):
            if result!=source: raise ValueError('group changed')
        else:
            _,c,pr,x,b=source.split()
            if result.split()[:4]!=['r',c,x,b]:
                raise ValueError('wrong native symbol')
    def run(data):
        return subprocess.run(lean_cmd,cwd=ROOT/'lean',env=lean_environment(),input='\n'.join(data)+'\n',
                              text=True,capture_output=True)
    tested=run(records)
    if tested.returncode or tested.stdout.strip()!=f'PASS words={5*count} groups={group_count}':
        raise ValueError(tested.stdout+tested.stderr)
    if negative:
        i=next(i for i,r in enumerate(records) if r.startswith('r '))
        f=records[i].split()
        f[-1]=str(int(f[-1])^1)
        wrong=run([*records[:i],' '.join(f)])
        if wrong.returncode==0 or 'native EP word' not in wrong.stderr:
            raise ValueError('corrupt emitted word accepted')
    return (observed,dict(groups=group_count,events=count,checked=tested.stdout.strip(),
                          packed_bytes={p:int(cols[2]) for p,cols in zip(POLICIES,packages)}))


def synthetic():
    rows=[]
    for rng in (4,8,12,15):
        for k in range(min(8,rng)+1):
            rows.append(f'g {k} {rng}')
            values={0,1,2**rng-1,2**rng}
            for j in range(32-5-rng+1):
                v=((1<<j)+4)<<k
                values.update(x for x in (v-1,v,v+1) if 0<=x<=2**rng)
            for cut in (10,2,0):
                for x in sorted(values):
                    q=x >> k
                    cap=32-5-rng
                    if q<5: bits=q+1+k
                    elif q-5>=(1<<cap)-1: bits=5+cap+rng
                    else: bits=5+2*((q-4).bit_length()-1)+k+1
                    rows.append(f'r {cut} {cut} {x} {bits}')
    return rows


def report(args):
    if args.out.exists(): raise FileExistsError(args.out)
    probe=args.probe/'RiceCodeProbe'
    build_id=json.loads((args.probe/'build.json').read_text())
    if sha(probe)!=build_id['binary_sha256'] or sha(SOURCE)!=build_id['source_sha256']:
        raise ValueError('native coding probe mismatch')
    original=json.loads(args.source.read_text())
    lean=ROOT/'lean';env=lean_environment();module='TSPred.RiceCode'
    subprocess.run(['lake','build',module],cwd=lean,env=env,check=True)
    subprocess.run(['lake','env','leanchecker',module],cwd=lean,env=env,check=True)
    with TemporaryDirectory() as tmp:
        a=Path(tmp)/'Audit.lean'
        names=('roundtrip','length_matches','suffix_fits','update_difference','minimum_on_prefix','same_step')
        a.write_text('import '+module+'\n'+''.join('#print axioms TSPred.R16.RiceCode.'+n+'\n' for n in names))
        proofs=subprocess.check_output(['lake','env','lean',a],cwd=lean,env=env,text=True)
        axioms={s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',proofs) for s in g.split(',')}
        if any('.'+n not in proofs for n in names) or not axioms<={'propext','Quot.sound','Classical.choice'}:
            raise ValueError('unexpected proof dependencies')
    cmd=['lake','env','lean','--run','CheckRiceCode.lean']
    vectors=synthetic()
    _,boundary=check(probe,cmd,vectors,sum(r.startswith('r ') for r in vectors),True)
    details,identities,pooled=[],[],defaultdict(Counter)
    for p in original['points']:
        seq,qp=p['sequence'],int(p['qp'])
        log=args.raw/f'{seq}_Q{qp}.log'
        if sha(log)!=p['log_sha256']:raise ValueError(f'native capture changed: {log}')
        inputs,cs=events(log.read_text())
        records,id_=check(probe,cmd,inputs,len(cs))
        if len(cs)!=p['events'] or id_['groups']!=p['groups']:raise ValueError('native input coverage')
        identities.append(dict(sequence=seq,qp=qp,native_log_sha256=sha(log),**id_))
        by_cell=defaultdict(Counter)
        for c,record in zip(cs,records):
            cut,x,b,d,*v=map(int,record.split()[1:])
            for i,policy in enumerate(POLICIES):
                k,bits,word=v[3*i:3*i+3]
                by_cell[policy,c,cut].update(events=1,selected_new_k=int(k!=v[0]),shorter=int(bits<b),longer=int(bits>b),
                                             parent_bins=b,test_bins=bits,delta_bins=bits-b)
        for policy in POLICIES:
            for c in range(3):
                for cut in (0,2,10):
                    counts={key:by_cell[policy,c,cut][key] for key in
                            ('events','selected_new_k','shorter','longer','parent_bins','test_bins','delta_bins')}
                    details.append(dict(sequence=seq,qp=qp,policy=policy,component='YUV'[c],cutoff=cut,**counts))
                    pooled[seq,policy,cut].update(counts)
                    pooled[seq,policy,'all'].update(counts)
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',details)
    write_csv(args.out/'per_sequence.csv',[dict(sequence=s,policy=p,cutoff=c,**v) for (s,p,c),v in pooled.items()])
    (args.out/'identity.json').write_text(json.dumps(dict(probe=build_id,source_sha256=sha(args.source),
        scope='actual frozen parent EP events in all QPs, packaged remainders only, alternate codewords checked bit for bit',
        corrupt_word='rejected',proofs=proofs.splitlines(),boundary=boundary,points=identities),indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('build','report'))
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_pps_r8_clean')
    p.add_argument('--source',type=Path)
    p.add_argument('--probe',type=Path)
    p.add_argument('--out',type=Path)
    args=p.parse_args()
    if args.action=='build': return build(args)
    if not all((args.probe,args.source,args.out)): p.error('report requires source, probe and output')
    report(args)


if __name__=='__main__': main()
