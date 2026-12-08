"""Verify fresh full PPS-median streams and label the provenance of each C/E working point."""
import argparse
import csv
from io import StringIO
import json
import os
from pathlib import Path
import statistics
import subprocess
from tempfile import TemporaryDirectory

from fixedq import actual_pps, parse_replay
from incumbent import audit
from results import ARCHIVE_SHA, BD, QPS, ROOT, collect, picture_rd, pictures, sha, write_csv
from ts_results_ledger import qp_result, sequence_result

GATE = 'r16_median_pps32'
METRICS = ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db')
SAMPLES = {'RaceHorsesC':('racec',150), 'Johnny':('johnny',300)}


def read(path):
    with path.open() as source:
        return list(csv.DictReader(source))


def decode_checked(row, decoder, mode, env, path, runs):
    stem=runs/row['result']
    if not path.is_file():
        temp=path.with_suffix('.partial')
        with temp.open('w') as f:
            subprocess.run([decoder,'-b',stem.with_suffix('.bin'),'-dph','1','-o',''],cwd=ROOT,
                env={**os.environ,'TS_FIXED_PREDICTOR':mode,**env},stdout=f,stderr=subprocess.STDOUT,check=True)
        temp.rename(path)
    text=path.read_text()
    n=int(row['frames'])
    if (f'TS_FIXED_PREDICTOR={mode};' not in text or sha(stem.with_suffix('.encode.log'))!=row['encode_log_sha']
            or sha(stem.with_suffix('.bin'))!=row['stream_sha'] or pictures(text,n,True)!=pictures(stem.with_suffix('.encode.log').read_text(),n,False)):
        raise ValueError(f'full native readback provenance or reconstructed pictures {path}')
    return text


def pps_observed(row, args):
    observer=args.runs/'fixedq_pps_fields_binary/DecoderApp'
    if sha(observer)!='dc7e92bf51a7b3645dc6dcd13d99eb2aa75788c574cf6ea79f0b1e4a065f05f1':
        raise ValueError('unexpected frozen PPS observer')
    log=args.raw/f"{row['sequence']}_Q{row['qp']}_pps.log"
    text=decode_checked(row,observer,GATE,{'TS_R16_FIXEDQ':'1'},log,args.runs)
    _, visited, skipped=parse_replay(text,GATE)
    return dict(**actual_pps(text,int(row['qp']),visited-skipped),pps_log_sha256=sha(log),
        pps_observer_sha256=sha(observer))


def bubbles(args):
    panel=args.results/'pps12_bubbles250'
    rows={(r['mode'],int(r['qp'])):r for r in read(panel/'rd_points.csv')}
    checked=[]
    for q in QPS:
        parent='current' if q < 32 else 'r16_median'
        base,gate=rows[parent,q],rows[GATE,q]
        if any(r['status']!='measured' or int(r['md5_pocs'])!=250 for r in (base,gate)):
            raise ValueError('incomplete full gate stream')
        paths=[args.runs/r['result'] for r in (base,gate)]
        streams=[s.with_suffix('.bin') for s in paths]
        logs=[s.with_suffix('.encode.log') for s in paths]
        if streams[0].read_bytes()!=streams[1].read_bytes() or any(sha(p)!=gate['stream_sha'] for p in streams):
            raise ValueError(f'full PPS-median stream differs from parent at QP{q}')
        original, chosen = [pictures(p.read_text(),250,False) for p in logs]
        if original!=chosen or picture_rd(logs[0])!=picture_rd(logs[1]):
            raise ValueError('full encoder picture differs')
        checked.append(dict(qp=q,parent=parent,matched_pictures=len(original),stream_sha256=sha(streams[1]),
            gate_encoder_sha256=gate['encoder_sha'],gate_decoder_sha256=gate['decoder_sha'],**pps_observed(gate,args)))
    derived=next(r for r in read(args.results/'working_point_halves.csv') if r['panel']=='bubbles250' and r['policy']=='high')
    live=next(r for r in read(panel/'sequence_bdrate.csv') if r['anchor']=='current' and r['test']==GATE)
    if any(float(live[k])!=float(derived[k]) for k in BD):
        raise ValueError('reported native curve differs from selected-parent curve')
    return dict(check='four fresh full gate encodes, equal original parent streams and per-POC bits/hex-PSNR/MD5',
                matches=checked,matched_encoder_pictures=sum(r['matched_pictures'] for r in checked))


def ce(args):
    if sha(args.archive)!=ARCHIVE_SHA:
        raise ValueError('changed repaired Current archive')
    with args.archive.open(encoding='utf-8-sig') as fp:
        archive={r[0].strip():[float(v) for v in r[1:5]] for r in csv.reader(fp) if len(r)>9 and r[9].strip()=='pass'}
    origin=audit(args.reports)
    station={(r['sequence'],int(r['qp'])):r for r in csv.DictReader(StringIO(origin['rd_points.csv'])) if r['experiment']=='R8-17'}
    earlier=read(args.results/'independent_pps9/rd_points.csv')
    gate_build=args.runs/'release_v7'
    meddec=args.runs/'release_v1/DecoderApp'
    ids=json.loads((args.results/'catalog.json').read_text())['source_releases']
    if any(sha(gate_build/app)!=ids['release_v7']['binaries'][app] for app in ('EncoderApp','DecoderApp')) or sha(meddec)!=ids['release_v1']['binaries']['DecoderApp']:
        raise ValueError('unexpected native binaries')
    args.out.mkdir(parents=True)
    args.raw.mkdir(parents=True,exist_ok=True)
    files, points, selected, curves, increments, profiles, checks = {}, [], [], [], [], [], []
    for seq,(prefix,frames) in SAMPLES.items():
        short=next(r for r in earlier if r['sequence']==seq and r['mode']==GATE)
        local={}
        for mode,tag,qs in ((GATE,'high',(32,37)), ('current','control',(37,))):
            for q in qs:
                r=collect(args.runs,'pps12_ce_high',frames,seq,mode,f'pps12_full/{prefix}_{tag}','release_v7',q,gate_build,args.runs,files)
                if (r['status']!='measured' or r['input_sha']!=short['input_sha'] or r['cfg_sha']!=short['cfg_sha']):
                    raise ValueError('unexpected C/E source or partial full result')
                points.append(r)
                local[mode,q]=r
                if mode==GATE:
                    stem=args.runs/r['result']
                    path=args.raw/f'{seq}_Q{q}_median.log'
                    decode_checked(r,meddec,'r16_median',{},path,args.runs)
                    checks.append(dict(sequence=seq,qp=q,verified_pictures=frames,stream_sha256=r['stream_sha'],
                        cross_log_sha256=sha(path),**pps_observed(r,args)))
        a37, g37=local['current',37],local[GATE,37]
        if [a37[k] for k in METRICS]!=archive[seq+'.Q37.*.lb']:
            raise ValueError(f'{seq} QP37 local Current does not reproduce repaired archive')
        profiles.append(dict(sequence=seq,qp=37,anchor='local full Current',test=GATE,
            enc_cpu_ratio_pct=100*g37['enc_cpu_s']/a37['enc_cpu_s'],dec_cpu_ratio_pct=100*g37['dec_cpu_s']/a37['dec_cpu_s']))
        paired={'current':[], 'r8_minimax':[]}
        for q in QPS:
            parent=station[seq,q]
            if (parent['status']!='pass' or parent['anchor_status']!='pass' or int(parent['planned_frames'])!=frames or
                    [float(parent['anchor_'+k]) for k in METRICS]!=archive[f'{seq}.Q{q}.*.lb']):
                raise ValueError('station comparator does not match the current archive')
            anchors={name:{k:float(parent[a+k]) for k in METRICS} for name,a in (('current','anchor_'),('r8_minimax','test_'))}
            actual=q>=32
            values=local[GATE,q] if actual else anchors['current']
            selected.append(dict(sequence=seq,qp=q,frames=frames,
                provenance='fresh public gate encode' if actual else 'measured station Current parent, low PPS policy',
                source=values['result'] if actual else f'{args.archive.name}::{seq}.Q{q}.*.lb',
                **{k:values[k] for k in METRICS}))
            for name,anchor in anchors.items():
                paired[name].append(dict(qp=q,status='measured',anchor_record_status='pass',test_record_status='pass',
                    **{'anchor_'+k:v for k,v in anchor.items()},**{'test_'+k:values[k] for k in METRICS}))
        for name,pairs in paired.items():
            r=sequence_result(pairs)
            if r['status']!='complete':
                raise ValueError('invalid four-source-point policy curve')
            # "measured_points" in the shared evaluator counts underlying RD
            # tuples. Here the actual gate binary produced exactly two of them.
            del r['measured_points']
            curves.append(dict(sequence=seq,anchor=name,test=GATE,gate_encoded_points=2,measured_parent_points=2,**r))
            increments.extend(dict(sequence=seq,anchor=name,test=GATE,selected_source='native gate' if q>=32 else 'station Current',
                                   **qp_result(pairs,q)) for q in QPS)
    write_csv(args.out/'native_rd_points.csv',points)
    write_csv(args.out/'selected_policy_points.csv',selected)
    write_csv(args.out/'policy_sequence_bdrate.csv',curves)
    write_csv(args.out/'policy_qp_bdrate.csv',increments)
    write_csv(args.out/'native_qp37_complexity.csv',profiles)
    write_csv(args.out/'policy_means.csv',[dict(anchor=name,sequences=2,fresh_gate_points=4,reused_parent_points=4,
        **{k:statistics.mean(r[k] for r in curves if r['anchor']==name) for k in BD}) for name in ('current','r8_minimax')])
    return dict(scope='two full sequence lengths, gate QP32/37 measured, QP22/27 measured low-PPS parent only',
        archive_sha256=ARCHIVE_SHA,station_report_sha256=sha(args.reports/'RE1-17.xlsm'),files=files,
        median_decoder_sha256=sha(meddec),high_pps_legacy_decodes=checks,
        native_measurements=len(points),native_matched_pictures=sum(r['md5_pocs'] for r in points))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('part',choices=('bubbles','ce'))
    p.add_argument('--results',type=Path,default=ROOT/'docs/experiments/results/r16_spatial')
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--reports',type=Path,default=ROOT/'runs/ts_amp/re1_received_1824')
    p.add_argument('--archive',type=Path,default=ROOT.parent/'HHI_baseline_fixed_2/experiments/anchors/anchor_bugfix_20261201/anchor_bugfix_20261201.csv')
    p.add_argument('--raw',type=Path,default=ROOT/'runs/ts_amp/pps12_ce_cross')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    args.runs=args.runs.resolve()
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=True)
    destination=args.out.resolve()
    with TemporaryDirectory(dir=destination.parent) as tmp:
        args.out=Path(tmp)/'checked'
        if args.part=='ce':
            evidence=ce(args)
            report=args.out/'identity.json'
        else:
            evidence=bubbles(args)
            report=args.out
        with report.open('x') as f:
            json.dump(evidence,f,indent=2,ensure_ascii=False)
            f.write('\n')
        args.out.rename(destination)


if __name__=='__main__':
    main()
