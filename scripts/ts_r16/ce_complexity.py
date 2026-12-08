"""Recover like-for-like CE timing for the 60 independently ranked full curves."""
import argparse
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path
from statistics import mean
import subprocess

from incumbent import CE, audit
from verify_next10 import extract
from results import ARCHIVE_SHA, BD, QPS, ROOT, sequence_result, sha, write_csv

SOURCE='83fd167c52f2ff2bce6eabee311e4d104cc95b97'
METRICS=('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db','enc_seconds','dec_seconds')
BASE='docs/experiments/results/'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--re2',type=Path,required=True)
    p.add_argument('--re1',type=Path,required=True)
    p.add_argument('--next10',type=Path,required=True)
    p.add_argument('--rank',type=Path,default=ROOT/'docs/experiments/results/r16_spatial/re1_received_ce/complete_ce_60.csv')
    p.add_argument('--archive',type=Path,default=ROOT.parent/'HHI_baseline_fixed_2/experiments/anchors/anchor_bugfix_20261201/anchor_bugfix_20261201.csv')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists() or sha(args.archive)!=ARCHIVE_SHA: raise ValueError('new directory and fixed reference required')
    ranking=list(csv.DictReader(args.rank.open()))
    if len(ranking)!=60 or len({r['experiment'] for r in ranking})!=60: raise ValueError('missing/duplicated rank')
    files={}
    def committed(path):
        raw=subprocess.check_output(['git','show',SOURCE+':'+BASE+path],cwd=ROOT)
        files[BASE+path]=hashlib.sha256(raw).hexdigest()
        return raw.decode('utf-8-sig')
    native={}
    def store(name,row):
        s,q=row['sequence'],int(row['qp'])
        if row['status']!='pass' or row.get('anchor_status','pass')!='pass' or (name,s,q) in native:
            raise ValueError(f'failed or repeated point {name} {s} QP{q}')
        native[name,s,q]={side+'_'+m:float(row[side+'_'+m]) for side in ('anchor','test') for m in METRICS}
    received=json.loads(committed('re1_re2_20261208/sources.json'))
    early=committed('bugfix_20261203/bugfix20/rd_points.csv')
    books={'Next10':extract(args.next10,args.archive),'RE1':audit(args.re1)}
    for batch,receipt in books.items():
        field='local_files_sha256' if batch=='Next10' else 'local_source_sha256'
        actual=json.loads(receipt['sources.json'])[field]
        if actual!=received['rounds'][batch][field]:
            raise ValueError(f'original station workbook mismatch {batch}')
    for data in (early,books['Next10']['rd_points.csv'],books['RE1']['rd_points.csv']):
        for r in csv.DictReader(StringIO(data)):
            if r['class_name'] in ('C','E') and r['configuration']=='LB':
                store(r['experiment'],r)
    digest=received['re2_extra_exports_sha256']['rd-points.csv']
    if sha(args.re2)!=digest: raise ValueError('unverified RE2 raw timing')
    ids={r['run_id']:r['experiment'] for r in ranking if r['round']=='RE2'}
    for r in csv.DictReader(args.re2.open(encoding='utf-8-sig')):
        if r['范围']!='CE': continue
        values=dict(sequence=r['序列'],qp=int(r['QP']),status=r['状态'],anchor_status=r['Current状态'])
        for side,prefix in (('anchor','Current '),('test','')):
            values.update({side+'_'+m:r[prefix+k] for m,k in zip(METRICS,('kbps','Ypsnr','Upsnr','Vpsnr','EncT[s]','DecT[s]'))})
        store(ids[r['方法']],values)
    anchors={r[0].strip():tuple(map(float,r[1:7])) for r in csv.reader(args.archive.open(encoding='utf-8-sig'))
             if r and len(r)>9 and r[9].strip()=='pass'}
    groups,perseq=[],[]
    for order,r in enumerate(ranking,1):
        name=r['experiment']
        per=[]
        for s in CE:
            pair=[dict(qp=q,status='measured',anchor_record_status='pass',test_record_status='pass',**native[name,s,q]) for q in QPS]
            for q,pt in zip(QPS,pair):
                if tuple(pt['anchor_'+m] for m in METRICS)!=anchors[f'{s}.Q{q}.*.lb']:
                    raise ValueError(f'unmatched original reference time or RD {name} {s} {q}')
            bd=sequence_result(pair)
            if bd['status']!='complete': raise ValueError('incomplete measured curve')
            times={side+'_'+m:sum(pt[side+'_'+m] for pt in pair) for side in ('test','anchor') for m in METRICS[4:]}
            per.append(dict(experiment=name,sequence=s,**{k:bd[k] for k in BD},**times,
                **{m+'_pct':100*times['test_'+m]/times['anchor_'+m] for m in METRICS[4:]}))
        for k in BD:
            if abs(mean(row[k] for row in per)-float(r[k]))>1e-9: raise ValueError('station rate ranking mismatch')
        perseq+=per
        times={side+'_'+m:sum(row[side+'_'+m] for row in per) for side in ('test','anchor') for m in METRICS[4:]}
        groups.append(dict(rank=order,experiment=name,round=r['round'],points=28,**{k:float(r[k]) for k in BD},
            improving_sequences=sum(row['bd_611_pct']<0 for row in per),worst_sequence=max(per,key=lambda x:x['bd_611_pct'])['sequence'],
            worst_bd_611_pct=max(row['bd_611_pct'] for row in per),**times,
            **{m+'_pct':100*times['test_'+m]/times['anchor_'+m] for m in METRICS[4:]}))
    if len(native)!=1680: raise ValueError('unexpected extra or missing measurements')
    criteria=('bd_611_pct','enc_seconds_pct','dec_seconds_pct')
    for row in groups:
        row['dominated_in_this_table']=any(all(other[k]<=row[k] for k in criteria) and
                                          any(other[k]<row[k] for k in criteria) for other in groups)
    args.out.mkdir(parents=True)
    write_csv(args.out/'groups.csv',groups)
    write_csv(args.out/'sequences.csv',perseq)
    (args.out/'identity.json').write_text(json.dumps(dict(source_commit=SOURCE,source_files=files,
        re2_export_sha256=digest,reference_sha256=ARCHIVE_SHA,previous_ranking_sha256=sha(args.rank),
        paired_points=len(native),checked_reference_fields=METRICS,
        timing='sum of original station seconds per method divided by the sum of the same reference points'),indent=2)+'\n')

if __name__=='__main__':
    main()
