"""Rebuild Current's two TS passes on frozen q and count conditional first-magnitude bits."""
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
CORPUS=ROOT.parent/'HHI_TS_pred/runs/ts_rule_lab_20261026/corpus'
DESIGN=('BQMall','BasketballDrill','FourPeople','Cactus')
CHECK=('PartyScene','RaceHorsesC','Johnny','KristenAndSara','BasketballDrive','MarketPlace','RitualDance','BQTerrace')
QPS=(22,27,32,37)
GEOMETRY={}


def geometry(w,h,scan):
    if (w,h) in GEOMETRY:
        recorded,size=GEOMETRY[w,h]
        if recorded!=scan:raise ValueError('scan changed within a shape')
        return size
    if min(w,h)<1 or max(w,h)>32 or w&(w-1) or h&(h-1):
        raise ValueError('invalid native geometry')
    # Rom.cpp g_log2TxSubblockSize, including 2x4, 4x2 and narrow rectangles.
    if min(w,h)==1:
        size=min(16,w*h)
    elif min(w,h)==2 and max(w,h)<=4:
        size=4
    else:
        size=16
    if sorted(scan)!=list(range(w*h)):raise ValueError('invalid scan')
    seen=set()
    for i in scan:
        if (i%w and i-1 not in seen) or (i>=w and i-w not in seen):raise ValueError('noncausal scan')
        seen.add(i)
    GEOMETRY[w,h]=(scan,size)
    return size


def count(tu,counts):
    w,h=tu['w'],tu['h']
    q,scan=tu['q'],tu['scan']
    if not tu['native_verified'] or len(q)!=w*h: raise ValueError('unverified native TU')
    size=geometry(w,h,scan)
    budget=w*h*7//4
    for start in range(0,len(scan),size):
        if budget<4:break
        group=scan[start:start+size]
        if not any(q[i] for i in group):continue
        partial={}
        ranks=[]
        seen=False
        for j,i in enumerate(group):
            if budget<4:break
            a=abs(q[i])
            budget-=int(seen or j+1!=size)
            if not a:
                partial[i]=0
                ranks.append(0)
                continue
            seen=True
            left=abs(q[i-1]) if i%w else 0
            above=abs(q[i-w]) if i>=w else 0
            high=max(left,above)
            rank=1 if a==high else a+int(a<high)
            ctx=int(left!=0)+int(above!=0)
            l=partial.get(i-1,2*int(left>1)) if i%w else 0
            u=partial.get(i-w,2*int(above>1)) if i>=w else 0
            state=max(l,u)
            gt=int(rank>1)
            # 0 = certainly at most 1, 1 = ambiguous, 2 = certainly above 1.
            partial[i]=state if not gt else 2 if rank%2 or state==0 else 1
            if (state==2 and high<=1) or (state==0 and high>1) or gt!=(a!=max(1,high)):
                raise ValueError('invalid prefix implication')
            if (partial[i]==2 and a<=1) or (partial[i]==0 and a>1):
                raise ValueError('incorrect recovered interval')
            counts[ctx][state][gt]+=1
            ranks.append(rank)
            budget-=2+gt
        for rank in ranks:
            if budget<4:break
            budget-=min(4,rank//2)


def entropy(z,o):
    return sum(v*math.log2((z+o)/v) for v in (z,o) if v)


def measure(counts):
    low,uncertain,high=counts
    a,b=low[0]+uncertain[0],low[1]+uncertain[1]
    c,d=high
    before,after=entropy(a+c,b+d),entropy(a+d,b+c)
    if (a+c)*(b+d)-(a+d)*(b+c)!=(a-b)*(d-c):raise ValueError('count identity')
    return dict(gt1_events=a+b+c+d,known_small_zero=low[0],known_small_one=low[1],
                unknown_zero=uncertain[0],unknown_one=uncertain[1],known_large_zero=c,known_large_one=d,
                before_bits=before,after_bits=after,saved_static_bits=before-after,
                product_decrease=(a-b)*(d-c),fewer_ones=d-c)


def point(folder,seq,qp):
    source=folder/f'{seq}_QP{qp}__R13-1'
    info=json.loads((source/'done.json').read_text())
    path=source/'corpus.jsonl.gz'
    task=info['task']
    if (not info['complete'] or not info['on_off_equal'] or info['sei_status']!='all_frames_MD5_verified'
            or task['sequence']!=seq or task['nominal_qp']!=qp or task['native_policy']!='r13_keep_hit_uniform'
            or hashlib.sha256(path.read_bytes()).hexdigest()!=info['data_sha256']):
        raise ValueError(f'unverified source {source}')
    counts=[[[0,0] for _ in range(3)] for _ in range(3)]
    total=positions=0
    with gzip.open(path,'rt') as f:
        header=json.loads(next(f))
        if header['native_policy']!=98:raise ValueError('different source mapping')
        for line in f:
            tu=json.loads(line)
            if tu['kind']=='footer':
                if tu!=info['footer'] or f.read().strip():raise ValueError('incorrect footer')
                break
            if tu['kind']!='tu' or not 0<=tu['poc']<info['frames']:raise ValueError('invalid event')
            count(tu,counts)
            total+=1
            positions+=len(tu['q'])
        else:raise ValueError('missing footer')
    footer=info['footer']
    if total!=footer['verified_tu'] or positions!=footer['positions'] or footer['bdpcm_tu'] or footer['unsupported_tu']:
        raise ValueError(f'coverage mismatch {source}')
    return counts,dict(frames=info['frames'],verified_tus=total,positions=positions,
                       source_sha256=info['data_sha256'],source_encoding=task['encoding_identity_status'])


def save(path,rows):
    with path.open('x',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--corpus',type=Path,default=CORPUS)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--split',choices=['design','check'],required=True)
    args=p.parse_args()
    if args.out.exists():raise FileExistsError(args.out)
    rows=[];per=[]
    for seq in DESIGN if args.split=='design' else CHECK:
        selected=[]
        for qp in QPS:
            counts,info=point(args.corpus,seq,qp)
            for ctx,t in enumerate(counts):
                selected.append(dict(sequence=seq,qp=qp,context=ctx,**measure(t),**info))
        rows.extend(selected)
        totals={k:sum(r[k] for r in selected) for k in ('gt1_events','before_bits','after_bits',
                'saved_static_bits','fewer_ones','known_large_zero','known_large_one')}
        per.append(dict(sequence=seq,**totals))
        print(seq,totals,flush=True)
    args.out.mkdir(parents=True)
    save(args.out/'per_context.csv',rows)
    save(args.out/'per_sequence.csv',per)


if __name__=='__main__':
    main()
