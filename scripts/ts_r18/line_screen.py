"""Find certified single-site traps on the stored R18-3 TU witnesses."""
import argparse
from collections import Counter
import csv
from functools import lru_cache
import gzip
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ts_r17'))
from verify import ENV, LEAN, verify_theorems
from build import RAW, digest
from results import write_csv


def rice_length(v, k):
    q = v >> k
    if q < 5:
        return q+1+k
    if q-5 >= (1<<12)-1:
        return 32
    return 6 + k + 2*((q-4).bit_length()-1)


def problem(record):
    arm, w, h, rice, _, _, _, _, weight, _, _, native = record[:12]
    assert arm==3 and len(record)==28+8*w*h
    prices = record[12:28]
    sites = [record[p:p+8] for p in range(28,len(record),8)]
    base = [abs(s[3]) for s in sites]
    start = [abs(s[7]) for s in sites]
    choices = []
    square = []
    for s,a in zip(sites,base):
        levels = [a,max(1,a-1),min(32767,a+1)] if a else [0,0,0]
        dist = {b:weight*(s[2]-rec)**2 for b,rec in zip(levels,s[4:7])}
        choices.append(list(dist))
        square.append(dist)

    @lru_cache(maxsize=None)
    def factor(p, a, left, up):
        if not a:
            return 0
        cut = sites[p][1]
        if not cut:
            rate = rice_length(a,rice)*32768
        else:
            pred = max(left,up)
            m = 1 if pred==a else a+int(a<pred)
            nonzero = int(left>0)+int(up>0)
            rate = prices[2*nonzero+int(m>1)]
            if m>1:
                rate += prices[6+m%2]
            if cut==10:
                for threshold in (2,4,6,8):
                    if m>=threshold:
                        rate += prices[6+threshold+int(m>=threshold+2)]
            if m>=cut:
                rate += rice_length((m-cut)//2,rice)*32768
        return square[p][a]+256*rate

    def energy(q):
        return sum(factor(p,a,q[p-1] if p%w else 0,q[p-w] if p>=w else 0) for p,a in enumerate(q))

    def local(q,p,a):
        total = factor(p,a,q[p-1] if p%w else 0,q[p-w] if p>=w else 0)
        if p%w+1<w:
            total += factor(p+1,q[p+1],a,q[p+1-w] if p>=w else 0)
        if p+w<len(q):
            total += factor(p+w,q[p+w],q[p+w-1] if p%w else 0,a)
        return total

    first = energy(base)-energy(start)
    if first != -native or first<0:
        raise ValueError('frozen energy disagrees with C++')
    return w,h,base,start,choices,square,energy,local,factor


def evaluate(record, traces, observed=None):
    w,h,base,start,choices,_,energy,local,factor=problem(record)
    sites = [record[p:p+8] for p in range(28,len(record),8)]
    first = energy(base)-energy(start)
    q = start.copy()
    passes = 0
    while True:
        if passes>=64:
            raise ValueError('bounded coordinate screen incomplete')
        edits = 0
        for k in range(3):
            for p in range(len(q)):
                if not q[p] or (p%w+2*(p//w))%3!=k:
                    continue
                options = [q[p],*choices[p]]
                b = min(options,key=lambda a:local(q,p,a))
                if q[p]!=b:
                    edits += 1
                    q[p] = b
        if not edits:
            break
        passes += 1
    stable = energy(q)
    if any(local(q,p,a)<local(q,p,q[p]) for p,levels in enumerate(choices) for a in levels):
        raise ValueError('not a coordinate minimum')

    best = stable
    witness = []
    exact_checks = 0
    gains = []
    best_line = -1
    for length,number,stride,step in [(w,h,1,w),(h,w,w,1)]:
        for line in range(number):
            path = [line*step+i*stride for i in range(length)]
            states = {0:(0,[])}
            for i,p in enumerate(path):
                alternatives = {}
                for b in choices[p]:
                    other = q[p-step] if line else 0
                    downstream = 0
                    if line+1<number:
                        z = p+step
                        downstream = factor(z,q[z],b,q[z-stride] if i else 0)
                    alternatives[b] = min((v+factor(p,b,a,other)+downstream,seq+[b])
                                          for a,(v,seq) in states.items())
                states = alternatives
            _, values = min(states.values())
            def substitute(values):
                v = q.copy()
                for p,b in zip(path, values):
                    v[p]=b
                return energy(v)
            improved = substitute(values)
            gains.append(stable-improved)
            if improved>stable:
                raise ValueError('row DP lost its input')
            size=1
            for p in path:
                size*=len(choices[p])
            if size<=128:
                brute = min(substitute(v) for v in product(*(choices[p] for p in path)))
                if brute!=improved:
                    raise ValueError('bounded line enumeration disagrees')
                exact_checks+=1
            if improved<best:
                best=improved
                best_line=len(gains)-1
                witness=[(p,q[p],b) for p,b in zip(path,values) if q[p]!=b]
    if best<stable and len(witness)<2:
        raise ValueError('spurious trap')
    individual = [local(q,p,b)-local(q,p,a) for p,a,b in witness]
    if any(delta<0 for delta in individual):
        raise ValueError('an isolated step was beneficial at the coordinate minimum')
    if observed is not None:
        expected=[passes,best_line,stable-best]
        final=q.copy()
        for p,a,b in witness:
            final[p]=b
        for p,site in enumerate(sites):
            sign=-1 if site[3]<0 else 1
            expected.extend([sign*q[p],sign*final[p]])
        if observed!=expected:
            raise ValueError('native line recurrence or reconstruction mismatch')
    traces.append([*record,*q,*gains])
    return dict(positions=len(q),passes=passes,initial_gain=first,
                extra_coordinate_gain=energy(start)-stable,additional_line_gain=stable-best,
                exhaustive_lines=exact_checks,changed_positions=len(witness),
                individual_costs=' '.join(map(str,individual)),
                change=' '.join(f'{p}/{a}/{b}' for p,a,b in witness))


def verify_parent(block, text):
    source=RAW/'j_selected'/block.name
    old=json.loads((source/'ok.json').read_text())
    path=source/old['attempt']/'encode.log.gz'
    if old['encode_log']!=digest(path):
        raise ValueError('changed first-sweep control')
    def control(lines,m):
        matching=[]
        for line in lines.splitlines():
            if line.startswith(('@R17JV ','@R18P ')):
                matching.append(line)
            if line.startswith(('@R17JS ','@R17JW ','@R18Y ')):
                label,method,rest=line.split(' ',2)
                if method==m:
                    matching.append((label,rest))
        return matching
    with gzip.open(path,'rt') as stream:
        if control(stream.read(),'2')!=control(text,'0'):
            raise ValueError('prior paired J or final-TU ownership changed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--panel',type=Path,required=True)
    parser.add_argument('--folder',type=Path,default=RAW/'j_selected')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('choose a new destination')
    identity = json.loads((args.panel/'identity.json').read_text())
    with (args.panel/'receipts.csv').open() as stream:
        receipts = list(csv.DictReader(stream))
    rows=[]
    traces=[]
    counts=[]
    native='line' in identity['build']['lattice']
    samples=0
    for point in receipts:
        seq,skip,qp = [point[key] for key in ('sequence','start','qp')]
        block = args.folder/f'{seq}_s{skip}_q{qp}'
        ok = json.loads((block/'ok.json').read_text())
        source = block/ok['attempt']/'encode.log.gz'
        if digest(source)!=point['observer_log_sha256']:
            raise ValueError('modified trial log')
        with gzip.open(source,'rt') as stream:
            text=stream.read()
        measured=[]
        if native:
            verify_parent(block,text)
            measured=[list(map(int,s.split()[1:])) for s in text.splitlines() if s.startswith('@R18D ')]
            [raw]=[s.split()[1:] for s in text.splitlines() if s.startswith('@R18C ')]
            blocks,repeated,improved,changed,maximum=map(int,raw[:5])
            if repeated>blocks or improved>blocks or changed<2*improved or maximum>=64:
                raise ValueError('invalid line activity')
            counts.append(dict(sequence=seq,start=skip,qp=qp,nonempty_trials=blocks,
                               changed_by_repetition=repeated,improved_by_line=improved,
                               line_level_edits=changed,max_repeated_passes=maximum,
                               coordinate_saving=raw[5],line_saving=raw[6],parent_replayed=True))
        for line in text.splitlines():
            if not line.startswith('@R18T '):
                continue
            samples+=1
            if line.startswith('@R18T 3 '):
                record=list(map(int,line.split()[1:]))
                observation=measured.pop(0) if native else None
                rows.append(dict(sequence=seq,start=skip,qp=qp,trace_number=samples,
                                 **evaluate(record,traces,observation)))
        if measured:
            raise ValueError('unmatched line samples')
    if samples!=identity['lattice_audit']['sampled_tus']:
        raise ValueError('Lean sample set is incomplete')
    aggregate = []
    for seq in sorted({r['sequence'] for r in rows}):
        selected = [r for r in rows if r['sequence']==seq]
        total = Counter()
        for r in selected:
            for field in ['positions','exhaustive_lines','initial_gain','extra_coordinate_gain','additional_line_gain']:
                total[field]+=r[field]
        aggregate.append(dict(sequence=seq,tus=len(selected),traps=sum(r['additional_line_gain']>0 for r in selected),
                              **dict(total)))
    proofs = verify_theorems('TSPred.LineSearch','TSPred.R18.Line',
                             ['interaction','cell_of','best_le','attained','optimal'])
    def replay(records):
        text = ''.join(' '.join(map(str,r))+'\n' for r in records)
        return subprocess.run(['lake','env','lean','--run','CheckLineSearch.lean'],
                              cwd=LEAN,env=ENV,input=text,capture_output=True,text=True,timeout=45)
    good = replay(traces)
    expected = [len(rows),sum(r[1]+r[2] for r in traces),sum(r['additional_line_gain'] for r in rows)]
    if good.returncode or good.stdout.split()!=['PASS',*map(str,expected)]:
        raise ValueError(good.stdout+good.stderr)
    corrupt=traces[0].copy()
    corrupt[-1]+=1
    bad=replay([corrupt])
    if not bad.returncode or 'line energy mismatch' not in bad.stderr:
        raise ValueError('incorrect line optimum accepted')
    info=dict(source=digest(args.panel/'identity.json'),statements=proofs,
              spec=digest(LEAN/'TSPred/LineSearch.lean'),replay=digest(LEAN/'CheckLineSearch.lean'),
              checked=good.stdout.strip(),corrupt_gain='rejected',energy_unit='1/(256*32768) bit equivalent')
    args.out.mkdir(parents=True)
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')
    write_csv(args.out/'samples.csv',rows)
    write_csv(args.out/'summary.csv',aggregate)
    if counts:
        write_csv(args.out/'activity.csv',counts)
    print(aggregate)


if __name__=='__main__':
    main()
