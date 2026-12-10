"""Report paired native J on the Current search trajectory. All costs are local to a transform owner."""
import argparse
from collections import Counter,defaultdict
from decimal import Decimal
import json
from pathlib import Path
from statistics import mean
import subprocess

from verify import ENV,LEAN,verify_theorems
from j_capture import CASES,ALL_CASES,FORWARD,PROBE,RAW,paths,validate
from results import sha,write_csv

METHODS=('r17_prefix','r17_price','r17_partition')
OWNERS=('intra_y','intra_separate_c','intra_pair_c','intra_joint_c','inter_separate','inter_joint_c')
COUNTS=('trials','q_changed','finite_pairs','anchor_only_invalid','test_only_invalid','both_invalid',
        'raw_lower','raw_higher','anchor_wins','test_wins','enters','leaves','comparable',
        'better_best','worse_best','regular_price_calls','swapped_prices','estimated_gt1')
SUMS=('anchor','test','rate_delta','dist_delta','best_anchor','best_test','gross_gain','gross_harm')
Q15=Decimal(32768)


def validate_counts(x):
    if (x['trials']!=sum(x[k] for k in ('finite_pairs','anchor_only_invalid','test_only_invalid','both_invalid')) or
            x['raw_lower']+x['raw_higher']>x['finite_pairs'] or x['better_best']+x['worse_best']>x['comparable'] or
            x['anchor_wins']+x['enters']!=x['test_wins']+x['leaves'] or x['swapped_prices']>x['regular_price_calls']):
        raise ValueError('inconsistent matched populations')
    raw=x['test']-x['anchor']
    best=x['best_test']-x['best_anchor']
    # Allow for the per-trial binary64 rounding followed by the native long-double sum.
    if (abs(raw-x['rate_delta']-x['dist_delta'])>max(1,x['anchor'],x['test'])*Decimal('1e-10')
        or abs(best-x['gross_harm']+x['gross_gain'])>max(1,x['best_anchor'],x['best_test'])*Decimal('1e-10')):
        raise ValueError('native J decomposition or clipped difference')


def metrics(x):
    validate_counts(x)
    raw=x['test']-x['anchor']
    best=x['best_test']-x['best_anchor']
    def ratio(a,b):
        return float(a/b) if b else None
    return {**{name:x[name] for name in COUNTS},
            'anchor_j_mean_q15':ratio(x['anchor'],x['finite_pairs']),
            'test_j_mean_q15':ratio(x['test'],x['finite_pairs']),
            'raw_delta_pct':ratio(100*raw,x['anchor']),'best_delta_pct':ratio(100*best,x['best_anchor']),
            'raw_delta_bits_per_1000':ratio(1000*raw,Q15*x['finite_pairs']),
            'best_delta_bits_per_1000':ratio(1000*best,Q15*x['comparable']),
            'raw_anchor_bits_sum':float(x['anchor']/Q15),
            'best_anchor_bits_sum':float(x['best_anchor']/Q15),
            **{k+'_bits_sum':float(x[k]/Q15) for k in ('rate_delta','dist_delta','gross_gain','gross_harm')},
            'raw_delta_bits_sum':float(raw/Q15),'best_delta_bits_sum':float(best/Q15)}


def parse(text):
    coverage,groups,samples={},{},[]
    for line in text.splitlines():
        if line.startswith('@R17JV '):
            owner,n,checked=map(int,line.split()[1:])
            if owner in coverage or n<0 or checked!=min(4,n)+n//4096:raise ValueError('buffer replay count')
            coverage[owner]=(n,checked)
        elif line.startswith('@R17JS '):
            v=line.split()[1:]
            key=tuple(map(int,v[:4]))
            if len(v)!=4+len(COUNTS)+len(SUMS) or key in groups:raise ValueError('wrong J summary schema')
            if any(index not in range(limit) for index,limit in zip(key,(3,2,6,3))):
                raise ValueError('unknown method, slice, owner, or component')
            nr=4+len(COUNTS)
            groups[key]=Counter({**dict(zip(COUNTS,map(int,v[4:nr]))),**dict(zip(SUMS,map(Decimal,v[nr:])))})
        elif line.startswith('@R17JW '):samples.append(line.split(' ',1)[1])
    if set(coverage)!=set(range(6)) or not 0<len(samples)<=288:
        raise ValueError('missing owner coverage or excessive witness set')
    for owner,(total,_) in coverage.items():
        for m in range(3):
            if total!=sum(r['trials'] for (a,i,o,c),r in groups.items() if a==m and o==owner):
                raise ValueError('unmatched number of reruns')
    # Identical denominators and incumbent win counts on all three interventions.
    for (m,i,o,c),r in groups.items():
        validate_counts(r)
        if any(r[k]<0 for k in COUNTS) or any(r[k]!=groups[0,i,o,c][k] for k in ('trials','anchor_wins')):
            raise ValueError('method was tested on a different trajectory')
    return coverage,groups,samples


def check_witnesses(samples):
    cmd=['lake','env','lean','--run','CheckShadowJ.lean']
    def run(data):
        return subprocess.run(cmd,cwd=LEAN,env=ENV,input='\n'.join(data)+'\n',text=True,capture_output=True)
    ok=run(samples)
    if ok.returncode or ok.stdout.strip()!=f'PASS witnesses={len(samples)}':
        raise ValueError(ok.stdout+ok.stderr)
    fields=samples[0].split()
    fields[22]=str(int(fields[22])^1)
    bad=run([' '.join(fields)])
    if bad.returncode==0 or 'native J mismatch' not in bad.stderr:
        raise ValueError('altered J was accepted')
    return ok.stdout.strip()


def main(lattice=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--probe',type=Path,default=PROBE)
    p.add_argument('--digest',required=True)
    p.add_argument('--folder',type=Path,default=RAW/'j_current')
    choices=ALL_CASES if lattice is not None else CASES
    p.add_argument('--cases',type=int,choices=range(len(choices)),nargs='+',default=list(range(len(CASES))))
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if len({choices[n] in FORWARD for n in args.cases})>1:
        p.error('report holdout and development separately')
    if args.out.exists() or len(set(args.cases))!=len(args.cases):p.error('use a new output and distinct cases')
    probe=args.probe.resolve()/args.digest
    source=json.loads((probe/'build.json').read_text())
    if source['encoder_sha256']!=args.digest or sha(probe/'EncoderApp')!=args.digest:
        raise ValueError('observer differs from the frozen build')
    if (probe/'lattice.json').is_file() != (lattice is not None):
        raise ValueError('select the report for this observation protocol')
    methods=METHODS
    lattice_traces=[]
    if lattice is not None:
        source['lattice']=json.loads((probe/'lattice.json').read_text())
        methods=tuple(source['lattice']['methods'])
    proofs=verify_theorems('TSPred.ShadowJ','TSPred.R17.ShadowJ',
                            ['improves','worsens','rejected_pair','change_bound'])
    totals=defaultdict(Counter)
    by_point=defaultdict(Counter)
    intervals=defaultdict(Counter)
    by_owner=defaultdict(Counter)
    owners=[];receipts=[];samples=[]
    for number in args.cases:
        case=choices[number]
        seq,start,q=case
        text,ok=validate(args.folder,probe/'EncoderApp',case)
        cover,groups,witnesses=parse(text)
        samples.extend(witnesses)
        if lattice is not None:
            if any(o not in (0,4) or c!=0 for _,_,o,c in groups):
                raise ValueError('lattice search outside its luma domain')
            lattice_traces.extend(s.split(' ',1)[1] for s in text.splitlines() if s.startswith('@R18T '))
        for (m,i,o,c),r in sorted(groups.items()):
            mode,scope=methods[m],('I' if i else 'B')
            owners.append(dict(sequence=seq,start=start,qp=q,method=mode,slice_type=scope,
                               owner=OWNERS[o],component='YUV'[c],**metrics(r)))
            for part in (scope,'all'):
                by_point[seq,start,q,mode,part].update(r)
                intervals[seq,start,mode,part].update(r)
                totals[mode,part].update(r)
            by_owner[mode,scope,o,c].update(r)
        logs=paths(args.folder,case)/ok['attempt']
        stored=sum(f.stat().st_size for f in logs.glob('*.log.gz'))
        receipts.append(dict(sequence=seq,start=start,qp=q,frames=32,matched_bytes=ok['matched_bytes'],
                             current_stream=ok['current_stream'],receipt=ok['current_receipt'],
                             observer_cpu_s=ok['observer_cpu_s'],readback_cpu_s=ok['readback_cpu_s'],
                             current_cpu_s=ok['current_cpu_s'],
                             observer_log_sha256=ok['encode_log'],decoder_log_sha256=ok['decode_log'],
                             calls=sum(n for n,_ in cover.values()),state_checks=sum(n for _,n in cover.values()),
                             witnesses=len(witnesses),stored_log_bytes=stored))
    if any(totals[m,'all']['swapped_prices']==0 for m in methods):
        raise ValueError('inactive quantizer')
    if lattice is None and any(totals[m,'all']['estimated_gt1']==0 for m in methods):
        raise ValueError('inactive estimator')
    extra={}
    if lattice is not None:
        extra=lattice(methods,totals,lattice_traces)
    check=check_witnesses(samples)
    # The private quantizer reuses the three observation channels for site
    # visits, amplitude edits and changed decisions due to child costs.
    labels={} if lattice is None else dict(regular_price_calls='positive_sites',
                 swapped_prices='amplitude_edits',estimated_gt1='child_decisions')
    if 'line' in source.get('lattice',{}):
        labels.update(swapped_prices='first_sweep_edits',estimated_gt1='first_sweep_child_decisions')
    def write_metrics(path,rows):
        write_csv(path,[{labels.get(k,k):v for k,v in r.items()} for r in rows])
    args.out.mkdir(parents=True)
    write_metrics(args.out/'owners.csv',owners)
    write_metrics(args.out/'windows.csv',[dict(sequence=s,start=t,qp=q,method=m,slice_type=i,**metrics(r))
              for (s,t,q,m,i),r in sorted(by_point.items())])
    write_metrics(args.out/'by_owner.csv',[dict(method=m,slice_type=i,owner=OWNERS[o],component='YUV'[c],**metrics(r))
              for (m,i,o,c),r in sorted(by_owner.items())])
    window_rows=[]
    for (s,t,m,i),r in sorted(intervals.items()):
        qps=[metrics(row) for (seq,start,_,mode,part),row in by_point.items() if (seq,start,mode,part)==(s,t,m,i)]
        window_rows.append(dict(sequence=s,start=t,method=m,slice_type=i,points=len(qps),
                    improved_best_points=sum(v['best_delta_pct']<0 for v in qps),**metrics(r)))
    write_metrics(args.out/'intervals.csv',window_rows)
    balanced=[]
    for m,i in sorted(totals):
        group=[r for r in window_rows if r['method']==m and r['slice_type']==i]
        balanced.append(dict(method=m,slice_type=i,intervals=len(group),
                    intervals_below_zero=sum(r['best_delta_pct']<0 for r in group),
                    **{k:mean(r[k] for r in group) for k in ('raw_delta_pct','best_delta_pct','best_delta_bits_per_1000')}))
    write_csv(args.out/'equal_intervals.csv',balanced)
    write_metrics(args.out/'summary.csv',[dict(method=m,slice_type=i,**metrics(r)) for (m,i),r in sorted(totals.items())])
    write_csv(args.out/'receipts.csv',receipts)
    info=dict(build=source,scope='one Current trajectory, paired transform-owner costs, always re-evaluate and commit Current',
              programs=len(receipts),pictures=32*len(receipts),owner_entries=sum(r['calls'] for r in receipts),
              replay_fingerprints=sum(r['state_checks'] for r in receipts),
              stored_log_bytes=sum(r['stored_log_bytes'] for r in receipts),witnesses=check,
              incorrect_cost='rejected',theorems=proofs,checker_sha256=sha(LEAN/'CheckShadowJ.lean'),**extra)
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info['pictures'],info['owner_entries'],check,info['stored_log_bytes'])


if __name__=='__main__':
    main()
