"""Audit the value of offering each subset of the same-syntax R18 candidates."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
import gzip
import json
from pathlib import Path
import subprocess

from line_screen import ENV, LEAN, RAW, digest, verify_theorems, write_csv
from selected_results import METHODS, read

SCOPES=('eligible','issued')
FIELDS=('trials','extra_planes','incumbent','identity','local','children','anchor','gain')


def log(folder,case):
    block=folder/case
    meta=json.loads((block/'ok.json').read_text())
    path=block/meta['attempt']/'encode.log.gz'
    if digest(path)!=meta['encode_log']:
        raise ValueError('modified native log')
    with gzip.open(path,'rt') as stream:
        text=stream.read()
    return meta,text


def audit(text,control):
    def previous(t):
        return [s for s in t.splitlines() if s.startswith(('@R17J','@R18T ','@R18P ','@R18Y '))]
    if previous(text)!=previous(control):
        raise ValueError('subset observer perturbed a prior search or the final Writer')
    data={}
    samples=[]
    for s in text.splitlines():
        if s.startswith('@R18BW '):
            samples.append(s.split(' ',1)[1])
        if not s.startswith('@R18B '):
            continue
        values=s.split()[1:]
        scope,mask=map(int,values[:2])
        if scope not in (0,1) or not 1<=mask<8 or (scope,mask) in data or len(values)!=10:
            raise ValueError('invalid subset summary')
        r=Counter(dict(zip(FIELDS,map(Decimal,values[2:]))))
        if (min(r.values())<0 or r['gain']>r['anchor'] or
                r['extra_planes']>mask.bit_count()*r['trials'] or
                r['trials']!=sum(r[k] for k in FIELDS[2:6]) or
                any(r[k] and not (mask&(1<<i)) for i,k in enumerate(FIELDS[3:6]))):
            raise ValueError('invalid marginal or offer count')
        data[scope,mask]=r
    if len(data)!=14 or not 0<len(samples)<=56:
        raise ValueError('missing or excessive subset records')
    for s in (0,1):
        if len({(data[s,m]['trials'],data[s,m]['anchor']) for m in range(1,8)})!=1:
            raise ValueError('non-identical reference populations')
        for field in ('gain','extra_planes'):
            f=[Decimal(0)]+[data[s,m][field] for m in range(1,8)]
            eps=(f[7]+1)*Decimal('1e-12') if field=='gain' else 0
            for a in range(8):
                for b in range(8):
                    if f[a|b]+eps<max(f[a],f[b]) or f[a]+f[b]+eps<f[a|b]+f[a&b]:
                        raise ValueError('nonmonotone or nonsubmodular measurement')
    return data,samples


def verify_singletons(data,eligible,issued):
    for s,rows in enumerate((eligible,issued)):
        for i,method in enumerate(METHODS):
            raw=rows[method]
            r=data[s,1<<i]
            n,edits,better,gross=(('tus','edited','better','gain_bits') if s else
                                    ('trials','q_changed','better_best','gross_gain_bits_sum'))
            if (r['trials']!=int(raw[n]) or r['extra_planes']!=int(raw[edits]) or
                    r['trials']-r['incumbent']!=int(raw[better]) or
                    abs(r['gain']/32768-Decimal(raw[gross]))>Decimal('0.0000001')):
                raise ValueError('singleton differs from the independent J summary')


def metrics(r):
    return {**{k:int(r[k]) for k in FIELDS[:6]},
            'accepted':int(r['trials']-r['incumbent']),
            'distinct_per_trial':float(r['extra_planes']/r['trials']) if r['trials'] else None,
            'base_bits':float(r['anchor']/32768),'gain_bits':float(r['gain']/32768),
            'conditional_j_pct':float(-100*r['gain']/r['anchor']) if r['anchor'] else None}


def records(table):
    rows=[]
    for (sequence,start,qp,scope,m),r in sorted(table.items()):
        parent=table[sequence,start,qp,scope,4]
        row=dict(sequence=sequence,start=start,qp=qp,scope=SCOPES[scope],mask=m,
                 offered='+'.join(str(i+1) for i in range(3) if (1<<i)&m),**metrics(r))
        if m&4:
            row.update(extra_vs_children_bits=float((r['gain']-parent['gain'])/32768),
                       extra_vs_children_planes=int(r['extra_planes']-parent['extra_planes']))
        rows.append(row)
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--panel',required=True,type=Path)
    p.add_argument('--folder',type=Path,default=RAW/'j_bank')
    p.add_argument('--out',required=True,type=Path)
    args=p.parse_args()
    if args.out.exists():
        p.error('use a new derivative directory')
    identity=json.loads((args.panel/'identity.json').read_text())
    if 'bank' not in identity['build']['lattice']:
        raise ValueError('wrong observation build')
    coverage=json.loads((args.panel/'final_writer/identity.json').read_text())
    if not coverage['complete_ownership']:
        raise ValueError('incomplete connection to final TUs')
    owners=read(args.panel/'windows.csv')
    chosen=read(args.panel/'final_writer/points.csv')
    points={}
    totals=defaultdict(Counter)
    samples=[]
    for receipt in read(args.panel/'receipts.csv'):
        seq,start,q=(receipt[k] for k in ('sequence','start','qp'))
        key=f'{seq}_s{start}_q{q}'
        before,parent=log(RAW/'j_selected',key)
        now,text=log(args.folder,key)
        if (before['current_receipt']!=now['current_receipt'] or now['current_stream']!=receipt['current_stream']
                or now['encode_log']!=receipt['observer_log_sha256']):
            raise ValueError('unmatched Current trajectory')
        data,trace=audit(text,parent)
        samples.extend(trace)
        def match(rows):
            return {r['method']:r for r in rows if (r['sequence'],r['start'],r['qp'])==(seq,start,q)
                    and r.get('slice_type','all')=='all'}
        verify_singletons(data,match(owners),match(chosen))
        for (scope,m),r in data.items():
            points[seq,start,q,scope,m]=r
            for name in (seq,'pooled'):
                totals[name,'','',scope,m].update(r)
    names=['first_or_offered','below_first','below_offered','tie_stays','append_floor',
           'marginal','diminishing','fixed_prior','repeated','group_floor']
    proofs=verify_theorems('TSPred.OfferSet','TSPred.R18.OfferSet',names)
    def check(rows):
        return subprocess.run(['lake','env','lean','--run','CheckOfferSet.lean'],cwd=LEAN,env=ENV,
                              input='\n'.join(rows)+'\n',text=True,capture_output=True,timeout=60)
    good=check(samples)
    if good.returncode or good.stdout.strip()!=f'PASS {len(samples)}':
        raise ValueError(good.stdout+good.stderr)
    bad=samples[0].split()
    bad[-1]=str(int(bad[-1])^1)
    rejected=check([' '.join(bad)])
    if not rejected.returncode or 'offer result mismatch' not in rejected.stderr:
        raise ValueError('modified saving accepted')
    info=dict(panel=digest(args.panel/'identity.json'),traces=len(samples),proofs=proofs,changed_gain='rejected',
              spec=digest(LEAN/'TSPred/OfferSet.lean'),checker=digest(LEAN/'CheckOfferSet.lean'),
              observations='all original trial and final Writer summaries were identical',
              unit='raw local equivalent bits, strictly better than both the prior and Current')
    args.out.mkdir(parents=True)
    write_csv(args.out/'points.csv',records(points))
    write_csv(args.out/'summary.csv',records(totals))
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')
    print(len(points),good.stdout.strip())


if __name__=='__main__':
    main()
