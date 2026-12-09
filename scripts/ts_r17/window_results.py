"""Validate completed interval pairs and integrate every component on its own common range."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean
import sys

from window_batch import ROOT,RAW,WINDOWS,MODES,PRICE_MODES,PARTITION_MODES,checked_inputs,release_file
sys.path.insert(0,str(ROOT/'scripts/ts_r16'))
from results import BD,QPS,collect,matched,qp_result,sequence_result,sha,write_csv
from picture_differences import parse


def actual(raw,mode,case,qp,spec,release,files):
    seq=case['sequence']
    start=case['start']
    version='anchor' if mode=='current' else release['directory']
    folder=f'{mode}/s{start:04d}'
    isolated=f'{folder}/{seq}_q{qp}'
    if (raw/isolated).is_dir():
        folder=isolated
    r=collect(raw,'R17_LBeu32',32,seq,mode,folder,version,qp,Path(spec['anchor_directory']),raw,files,start)
    if r['status']!='measured':raise ValueError(f'incomplete {mode} {seq} {start} QP{qp}')
    expected=spec['anchor_programs'] if mode=='current' else release['binaries']
    if (r['encoder_sha']!=expected['EncoderApp'] or r['decoder_sha']!=expected['DecoderApp'] or
            r['input_sha']!=case['input_sha256'] or r['cfg_sha'].split()!=case['configuration_sha256']):
        raise ValueError('wrong frozen binaries or source data')
    frames=parse(r,raw,case['fps'])
    if frames[0].slice_type!='I' or any(p.slice_type!='B' for p in frames[1:]):
        raise ValueError('unexpected low-delay coding structure')
    # The first picture remains a real reference for the following B pictures.
    # This diagnostic changes only which logged pictures enter the metric.
    tail=frames[1:]
    r.update(start=start,last=case['last'],interval_sha256=case['interval_sha256'],
             initial_bits=frames[0].bits,total_bits=sum(p.bits for p in frames))
    t=dict(r,frames=len(tail),rate_kbps=round(sum(p.bits for p in tail)*case['fps']/(1000*len(tail)),4))
    for i,c in enumerate('yuv'):
        t[f'psnr_{c}_db']=round(mean(p.psnr[i] for p in tail),4)
    return r,t


def ratios(a,b):
    return {k+'_ratio_pct':100*sum(r[k] for r in b)/sum(r[k] for r in a)
            for k in ('enc_cpu_s','dec_cpu_s','enc_elapsed_s')}


def run(args):
    spec=json.loads(WINDOWS.read_text())
    releases={mode:json.loads(release_file(mode).read_text()) for mode in args.modes}
    if args.out.exists():raise FileExistsError(args.out)
    for start in sorted({w['start'] for w in spec['panels']}):checked_inputs(spec,start)
    comparisons=[('current',m) for m in args.modes]
    for joint,syntax,quant in (MODES[1:],PRICE_MODES,PARTITION_MODES):
        if joint in args.modes:
            comparisons.extend((m,joint) for m in (syntax,quant) if m in args.modes)
    if 'r17_prefix' in args.modes and 'r17_price' in args.modes:
        comparisons.append(('r17_prefix','r17_price'))
    if 'r17_partition' in args.modes:
        comparisons.extend((m,'r17_partition') for m in ('r17_prefix','r17_price') if m in args.modes)
    points,curves,sensitivity,increments,interactions=[],[],[],[],[]
    files={}; by_mode=defaultdict(list)
    for case in spec['panels']:
        seq=case['sequence']
        start=case['start']
        grid={}
        for mode in ['current',*args.modes]:
            for qp in QPS:
                item=actual(args.raw,mode,case,qp,spec,releases.get(mode),files)
                grid[mode,qp]=item
                points.append(item[0])
                by_mode[mode].append(item[0])
        for a,b in comparisons:
            key=dict(sequence=seq,start=start,last=case['last'],anchor=a,test=b)
            base=[grid[a,q][0] for q in QPS]
            test=[grid[b,q][0] for q in QPS]
            for index in (0,1):
                pairs=[matched(grid[a,q][index],grid[b,q][index]) for q in QPS]
                rate=sequence_result(pairs)
                if rate['status']!='complete' or rate['imputed_points']:raise ValueError('invalid curve')
                if index==0:
                    curves.append(dict(**key,**rate,**ratios(base,test),
                        equal_streams=sum(x['stream_sha']==y['stream_sha'] for x,y in zip(base,test))))
                    for q in QPS:increments.append(dict(**key,**qp_result(pairs,q)))
                else:sensitivity.append(dict(**key,first_poc=1,last_poc=31,**rate))
        for family in (MODES[1:],PRICE_MODES,PARTITION_MODES):
            if not set(family)<=set(args.modes):continue
            for q in QPS:
                current,both,syntax,quant=[grid[m,q][0] for m in ('current',*family)]
                metrics=['total_bits','rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']
                interactions.append(dict(sequence=seq,start=start,qp=q,joint=family[0],**{
                    'joint_minus_syntax_minus_quant_plus_current_'+k:round(both[k]-syntax[k]-quant[k]+current[k],9)
                    for k in metrics}))
    summaries=[];by_start=[];stability=[]
    for a,b in comparisons:
        for seq in [*sorted({r['sequence'] for r in points}),'mean']:
            def selected(rows):
                return [r for r in rows if seq=='mean' or r['sequence']==seq]
            rows=[r for r in selected(curves) if (r['anchor'],r['test'])==(a,b)]
            if len(rows)!=(4 if seq=='mean' else 2):raise ValueError('unbalanced window pair')
            stats={k:mean(r[k] for r in rows) for k in BD}
            summaries.append(dict(sequence=seq,anchor=a,test=b,windows=len(rows),
                improved_windows=sum(r['bd_611_pct']<0 for r in rows),**stats,
                **ratios(selected(by_mode[a]),selected(by_mode[b]))))
        blocks=[r for r in curves if (r['anchor'],r['test'])==(a,b)]
        tails=[r for r in sensitivity if (r['anchor'],r['test'])==(a,b)]
        for offset in sorted({r['start'] for r in blocks}):
            per_time=[r for r in blocks if r['start']==offset]
            by_start.append(dict(start=offset,last=offset+31,anchor=a,test=b,sequences=len(per_time),
                                 **{k:mean(r[k] for r in per_time) for k in BD}))
        sequence_signs=[r['bd_611_pct'] for r in summaries if (r['anchor'],r['test'])==(a,b) and r['sequence']!='mean']
        time_signs=[r['bd_611_pct'] for r in by_start if (r['anchor'],r['test'])==(a,b)]
        improved=sum(r['bd_611_pct']<0 for r in blocks)
        stable=improved>=3 and max(sequence_signs)<0 and max(time_signs)<0
        worst=max(blocks,key=lambda r:r['bd_611_pct'])
        stability.append(dict(anchor=a,test=b,windows=len(blocks),improved=improved,
                              sequence_means_below_zero=sum(v<0 for v in sequence_signs),
                              time_means_below_zero=sum(v<0 for v in time_signs),
                              passes_window_rule=int(stable),worst_sequence=worst['sequence'],
                              worst_start=worst['start'],worst_611_pct=worst['bd_611_pct'],
                              poc_1_31_mean_pct=mean(r['bd_611_pct'] for r in tails)))
    args.out.mkdir(parents=True)
    for name,rows in [('rd_points',points),('windows',curves),('summary',summaries),
                      ('by_start',by_start),('stability',stability),
                      ('qp_bdrate',increments),('poc_1_31',sensitivity),('factorial_qp',interactions)]:
        if rows:write_csv(args.out/(name+'.csv'),rows)
    files[str(WINDOWS)]=sha(WINDOWS)
    for mode in args.modes:
        path=release_file(mode)
        files[path.name]=sha(path)
    (args.out/'sources.json').write_text(json.dumps(dict(files=files,measurements=len(points),
        decoded_pictures=sum(r['md5_pocs'] for r in points)),indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=RAW)
    p.add_argument('--modes',choices=MODES[1:]+PRICE_MODES+PARTITION_MODES,nargs='+',default=list(MODES[1:]))
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if len(set(args.modes))!=len(args.modes):p.error('duplicate method')
    run(args)
