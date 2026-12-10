"""Check that the selected luma trials at the final Writer match the original decoder's signed TUs."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import gzip
import json
from pathlib import Path

from build import METHODS, RAW, ROOT, digest
from line_build import ARMS
from j_capture import FORWARD, HOLDOUT, WRITER_BANNER
from results import write_csv


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def match_pilot(data,point,text):
    rows=read(data.parent/'r18_lattice/pilot/receipts.csv')
    old=next((r for r in rows if r['current_stream']==point['current_stream']),None)
    if old is None:
        return ''
    seq,start,q=old['sequence'],old['start'],old['qp']
    path=RAW/'j_current'/f'{seq}_s{start}_q{q}'
    receipt=json.loads((path/'ok.json').read_text())
    archived=path/receipt['attempt']/'encode.log.gz'
    if digest(archived)!=old['observer_log_sha256']:
        raise ValueError('pilot log identity')
    def measurements(log):
        return [s for s in log.splitlines() if s.startswith(('@R17J','@R18T '))]
    with gzip.open(archived,'rt') as stream:
        if measurements(stream.read())!=measurements(text):
            raise ValueError('TU tracking perturbed the pilot search')
    return 'identical'


def decoder(path):
    # The decoder trace is in syntax order. Reconstruct the same 64-bit
    # per-picture digest from TU shape and every signed luma coefficient.
    hashes = [14695981039346656037]*32
    counts = [0]*32
    with path.open() as stream:
        for line in stream:
            if not line.startswith('@R17TU '):
                continue
            poc, comp, width, height, _, _, _, *body = map(int, line.split()[1:])
            if comp:
                continue
            if not 0<=poc<32 or len(body)!=width*height*2:
                raise ValueError('incomplete signed Current TU')
            counts[poc] += 1
            for number in [width,height,*body[width*height:]]:
                hashes[poc] = ((hashes[poc] ^ (number & 0xffffffff))*1099511628211) & ((1<<64)-1)
    return dict(enumerate(zip(counts,hashes)))


COUNTS = ['tus','edited','better','worse','lost']
SUMS = ['anchor','rate','raw','gain','harm']


def parse(text, original, methods=METHODS):
    pictures = {}
    groups = {}
    missing = stale = 0
    for line in text.splitlines():
        if line.startswith('@R18P '):
            p, n, lost, invalid, h = map(int,line.split()[1:])
            if p in pictures or min(n,lost,invalid)<0 or lost+invalid>n:
                raise ValueError('invalid Writer coverage')
            pictures[p] = n,h
            missing += lost
            stale += invalid
        elif line.startswith('@R18Y '):
            row = line.split()[1:]
            m, i, o = map(int,row[:3])
            key = methods[m], ('I' if i else 'B'), o
            if m not in range(3) or i not in (0,1) or o not in (0,4) or len(row)!=13 or key in groups:
                raise ValueError('selected trial schema')
            x = Counter(dict(zip(COUNTS,map(int,row[3:8]))))
            x.update(dict(zip(SUMS,map(Decimal,row[8:]))))
            if x['better']+x['worse']>x['edited'] or x['edited']>x['tus'] or x['lost']>x['worse']:
                raise ValueError('impossible selected decision count')
            groups[key]=x
    if len(groups)!=12 or pictures!=original:
        raise ValueError('issued luma residuals differ from independent Current decode')
    issued = sum(n for n,h in original.values())
    for m in methods:
        if sum(x['tus'] for (mode,i,o),x in groups.items() if mode==m)!=issued-missing-stale:
            raise ValueError('unaccounted Current trial')
    return groups,dict(issued=issued,missing=missing,stale=stale,matched=issued-missing-stale)


def metrics(x):
    best = x['harm']-x['gain']
    return {**{k:x[k] for k in COUNTS},
            **{k+'_bits':float(x[k]/32768) for k in SUMS},
            'dist_bits':float((x['raw']-x['rate'])/32768),
            'effective_bits':float(best/32768),
            'effective_j_pct':float(100*best/x['anchor']) if x['anchor'] else None,
            'raw_j_pct':float(100*x['raw']/x['anchor']) if x['anchor'] else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--panel',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--folder',type=Path,default=RAW/'j_selected')
    args=parser.parse_args()
    if args.out.exists():
        parser.error('use a new destination')
    identity = json.loads((args.panel/'identity.json').read_text())
    binary = identity['build']['lattice']
    methods=tuple(binary['methods'])
    if not binary.get('selected') or methods not in (METHODS,ARMS):
        raise ValueError('a verified selected-Y report is required')
    data = ROOT/'docs/experiments/results/r17_binary'
    checks = read(data/'anchor_exposure/checks.csv')
    registered = {(r['sequence'],r['start'],r['qp'],r['stream'],r['log']) for r in checks}
    point_rows, owner_rows, coverage, anchors = [], [], [], []
    totals = defaultdict(Counter)
    receipts = read(args.panel/'receipts.csv')
    if len(receipts)!=identity['programs']:
        raise ValueError('panel interrupted')
    for r in receipts:
        seq,start,q = r['sequence'],r['start'],r['qp']
        path = args.folder/f'{seq}_s{start}_q{q}'
        receipt = json.loads((path/'ok.json').read_text())
        trace = ROOT/f'runs/ts_amp_r17/window_traces/{seq}_{start}_q{q}_prefix_observer.log'
        archived = path/receipt['attempt']/'encode.log.gz'
        if digest(archived)!=r['observer_log_sha256'] or binary['encoder']!=receipt['observer']:
            raise ValueError('changed observer or native Reader source')
        if (seq,int(start),int(q)) in FORWARD:
            trace=path/'selected_decoder.json'
            original=json.loads(trace.read_text())
            spec=json.loads(HOLDOUT.read_text())
            if (original['reader']!=spec['reader'] or original['stream']!=r['current_stream'] or
                    original['anchor_receipt']!=r['receipt'] or binary['encoder']!=spec['probe']):
                raise ValueError('incompatible holdout Reader')
            expected={int(k):tuple(v) for k,v in original['pictures'].items()}
            anchors.append(original['point'])
        else:
            if (seq,start,q,r['current_stream'],digest(trace)) not in registered:
                raise ValueError('unregistered development trace')
            expected=decoder(trace)
        with gzip.open(archived,'rt') as stream:
            text=stream.read()
        if WRITER_BANNER not in text:
            raise ValueError('wrong private mode')
        group,counts = parse(text,expected,methods)
        key = dict(sequence=seq,start=start,qp=q)
        coverage.append(dict(**key,**counts,stream=r['current_stream'],reader_log=digest(trace),
                             repeated_trial_summary=match_pilot(data,r,text) if methods==METHODS else ''))
        by_method = defaultdict(Counter)
        for (m,i,o),x in sorted(group.items()):
            owner_rows.append(dict(**key,method=m,slice_type=i,owner=o,**metrics(x)))
            by_method[m].update(x)
            for sequence in (seq,'pooled'):
                for scope in (i,'all'):
                    totals[sequence,m,scope].update(x)
        for m,x in by_method.items():
            point_rows.append(dict(**key,method=m,**metrics(x)))
    info = dict(panel_sha256=digest(args.panel/'identity.json'),pictures=len(receipts)*32,
                equivalent_pilot_points=sum(r['repeated_trial_summary']=='identical' for r in coverage),
                **{k:sum(r[k] for r in coverage) for k in ['issued','matched','missing','stale']})
    info['complete_ownership'] = info['issued']==info['matched'] and info['issued']>0
    args.out.mkdir(parents=True)
    if anchors:
        write_csv(args.out/'current_points.csv',anchors)
    write_csv(args.out/'coverage.csv',coverage)
    write_csv(args.out/'owners.csv',owner_rows)
    write_csv(args.out/'points.csv',point_rows)
    write_csv(args.out/'summary.csv',[
        dict(sequence=s,method=m,slice_type=i,**metrics(x)) for (s,m,i),x in sorted(totals.items())])
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info)


if __name__=='__main__':
    main()
