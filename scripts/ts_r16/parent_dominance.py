"""Price a pointwise parent selector with all component qualities preserved, before signalling."""
import argparse
import csv
from io import StringIO
import json
from pathlib import Path
from statistics import mean

from incumbent import CE, audit
from results import BD, QPS, ROOT, matched, sequence_result, sha, write_csv

METRICS=('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db')

def station(reports):
    receipt=audit(reports)
    rows=list(csv.DictReader(StringIO(receipt['rd_points.csv'])))
    data={}
    for r in rows:
        name=r['experiment']
        if r['class_name'] not in ('C','E') or name not in ('R8-17','R8-11'): continue
        if r['status']!='pass' or r['anchor_status']!='pass': raise ValueError('incomplete official point')
        for label,side in ((name,'test'),('current','anchor')):
            s,q=r['sequence'],int(r['qp'])
            point=dict(sequence=s,qp=q,status='measured',input_sha='station:'+s,cfg_sha=r['configuration'],frames=r['planned_frames'],
                **{k:float(r[side+'_'+k]) for k in METRICS},enc_cpu_s=float(r[side+'_enc_seconds']),
                dec_cpu_s=float(r[side+'_dec_seconds']))
            if data.setdefault((s,q,label),point)!=point: raise ValueError('inconsistent anchor')
    return data,CE,'R8-11',dict(source='audited RE1 original workbooks',fingerprints=json.loads(receipt['sources.json'])['local_source_sha256'])

def local(folder,runs):
    with (folder/'rd_points.csv').open() as f: rows=list(csv.DictReader(f))
    phase=rows[0]['phase']
    if phase not in ('dev_pps_r8_3','pps_r8_race150'): raise ValueError('wrong phase')
    second='r8_reject_sparse_max' if phase=='dev_pps_r8_3' else 'r16_pps_minimax_reject'
    alt='R8-11' if phase=='dev_pps_r8_3' else 'R16-14'
    labels={'current':'current','r8_minimax':'R8-17',second:alt}
    data={}
    for r in rows:
        if r['mode'] not in labels: continue
        if r['status']!='measured' or sha((runs/r['result']).with_suffix('.bin'))!=r['stream_sha']:
            raise ValueError('missing or changed local output')
        q=int(r['qp'])
        data[r['sequence'],q,labels[r['mode']]]=dict(r,qp=q,**{k:float(r[k]) for k in (*METRICS,'enc_cpu_s','dec_cpu_s')})
    return data,sorted({r['sequence'] for r in rows}),alt,dict(source=phase,table_sha256=sha(folder/'rd_points.csv'))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    src=p.add_mutually_exclusive_group(required=True)
    src.add_argument('--reports',type=Path)
    src.add_argument('--panel',type=Path)
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists(): raise FileExistsError(args.out)
    grid,seqs,alt,identity=station(args.reports) if args.reports else local(args.panel,args.runs)
    if len(grid)!=3*len(seqs)*4: raise ValueError('incomplete frozen native parents')
    folds,groups,points=[],[],[]
    for strict in (False,True):
        policy='strict_all_psnr' if strict else 'nondecreasing_all_psnr'
        table={}
        nalt=0
        for seq in seqs:
            for q in QPS:
                orig,candidate=(grid[seq,q,name] for name in ('R8-17',alt))
                lower=candidate['rate_kbps']<orig['rate_kbps']
                deltas=[candidate[k]-orig[k] for k in METRICS[1:]]
                use=lower and (min(deltas)>0 if strict else min(deltas)>=0)
                nalt+=use
                table[seq,q]=candidate if use else orig
                points.append(dict(policy=policy,sequence=seq,qp=q,selected=alt if use else 'R8-17',
                    alternative_minus_incumbent_kbps=candidate['rate_kbps']-orig['rate_kbps'],
                    **{'alternative_minus_incumbent_'+k:d for k,d in zip(METRICS[1:],deltas)},
                    dual_enc_cpu_seconds=orig['enc_cpu_s']+candidate['enc_cpu_s']))
        for base in ('current','R8-17'):
            scores=[]
            overall=[0.,0.,0.,0.]
            for seq in seqs:
                anchors=[grid[seq,q,base] for q in QPS]
                chosen=[table[seq,q] for q in QPS]
                result=sequence_result([matched(a,b) for a,b in zip(anchors,chosen)])
                if result['status']!='complete': raise ValueError('invalid full curve')
                times=[sum(r['enc_cpu_s'] for r in anchors),
                       sum(grid[seq,q,m]['enc_cpu_s'] for q in QPS for m in ('R8-17',alt)),
                       sum(r['dec_cpu_s'] for r in anchors),sum(r['dec_cpu_s'] for r in chosen)]
                overall=[x+y for x,y in zip(overall,times)]
                scores.append({k:result[k] for k in BD})
                folds.append(dict(policy=policy,anchor=base,sequence=seq,**scores[-1],
                    dual_encoder_pct=100*times[1]/times[0],selected_parent_decoder_pct=100*times[3]/times[2]))
            groups.append(dict(policy=policy,anchor=base,selected_alternative_points=nalt,total_points=4*len(seqs),
                improved_sequences=sum(r['bd_611_pct']<0 for r in scores),**{k:mean(r[k] for r in scores) for k in BD},
                dual_encoder_pct=100*overall[1]/overall[0],selected_parent_decoder_pct=100*overall[3]/overall[2]))
    args.out.mkdir(parents=True)
    write_csv(args.out/'points.csv',points)
    write_csv(args.out/'sequences.csv',folds)
    write_csv(args.out/'groups.csv',groups)
    (args.out/'identity.json').write_text(json.dumps(dict(**identity,alternative=alt,
        scope='existing complete parents at a given operating point, before explicit signalling; PSNR rounded as reported'),
        indent=2)+'\n')

if __name__=='__main__':
    main()
