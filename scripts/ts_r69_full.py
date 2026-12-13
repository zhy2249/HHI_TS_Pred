#!/usr/bin/env python3
"""Prepare or run a single fully identified LBeu point; publish BD only for complete normal encoder pairs."""
import argparse
import csv
import fcntl
import hashlib
import json
import math
import os
import re
import resource
import socket
import statistics
import subprocess
import tempfile
import time
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_durable_result import sync_directory,sync_files
from ts_fixed_analyze import bd_rate
from ts_fixed_quality_bridge import value
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,SITE,SOURCE,sha,git

VERSION='ce7ae78f6fce77a60083dfa8a97404a3a4bd61ba'
PANEL={'C':['BasketballDrill','BQMall','PartyScene','RaceHorsesC'],'E':['FourPeople','Johnny','KristenAndSara']}
QPS=(22,27,32,37)
CANDIDATE={'EncoderApp':'0ca02435b7f0f3dce15ad12860f962e2e144519d68f85bc372ba0449ca4ec0a9',
           'DecoderApp':'d05d4eea6285cf62ac0d961c8cc47771ba6ab6733599620c58a61380ef51b4fb'}


def cpu():
    st=resource.getrusage(resource.RUSAGE_CHILDREN)
    return st.ru_utime+st.ru_stime


def read_meta(path):
    return json.loads(path.read_text())


def prepare(args):
    dirs={'reference':args.reference.resolve(),'candidate':args.candidate.resolve()}
    official=read_meta(ROOT/'docs/experiments/results/retrained_cabac_anchor_20261211.json')['build']['binaries']['reference']
    signatures={}
    for role,d in dirs.items():
        signatures[role]={b:sha(d/b) for b in ('EncoderApp','DecoderApp')}
        if signatures[role]!=(CANDIDATE if role=='candidate' else {b:official[b] for b in signatures[role]}):
            raise ValueError(f'{role} binary is not the registered coding revision')
    cfg=SITE/'cfg/encoder_lowdelay_nx2High.cfg'
    seq={}
    for group,names in PANEL.items():
        for n in names:
            cf=SITE/'cfg/per-sequence'/f'{n}.cfg'
            settings={k:v.strip() for k,v in re.findall(r'^\s*(\w+)\s*:\s*([^#\r\n]+)',cf.read_text(),re.M)}
            src=(args.videos/('class'+group)/settings['InputFile']).resolve()
            frames=int(settings['FramesToBeEncoded']);w=int(settings['SourceWidth']);h=int(settings['SourceHeight'])
            if int(settings.get('FrameSkip','0'))!=0 or settings['InputBitDepth']!='8' or src.stat().st_size<frames*w*h*3//2:
                raise ValueError(f'unregistered source format for {n}')
            seq[n]=dict(group=group,source=str(src),source_sha=sha(src),sequence_cfg=str(cf),cfg_sha=sha(cf),frames=frames,
                        width=w,height=h,frame_rate=int(settings['FrameRate']))
    jobs=[]
    for n,s in seq.items():
        for qp in QPS:
            for role,d in dirs.items():
                jobs.append(dict(name=n,qp=qp,role=role,frames=s['frames'],cwd=str(SITE),
                    encode=[str(d/'EncoderApp'),'-c',str(cfg),'-c',s['sequence_cfg'],'-i',s['source'],'-q',str(qp),
                        '-b','stream.bin','-f',str(s['frames']),'--PrintHexPSNR=1','--SEIDecodedPictureHash=1','--FrameSkip=0','-o',''],
                    decode=[str(d/'DecoderApp'),'-b','stream.bin'],tool_environment={'TS_R69_MODE':'7'} if role=='candidate' else {}))
    if args.archived_identity:
        reg=read_meta(args.archived_identity)
        if (reg['candidate']!=VERSION or reg['anchor']!=SOURCE or reg['programs']!=signatures or
                sha(args.archived_identity.parent/reg['source_archive'])!=reg['archive_sha'] or
                any(seq[n]['source_sha']!=v for n,v in reg['video_shas'].items()) or set(reg['video_shas'])!=set(seq)):
            raise ValueError('portable source, binary or video identity mismatch')
        candidate_tree,anchor_tree=reg['candidate_source'],reg['anchor_source']
    else:
        candidate_tree,anchor_tree=git('rev-parse',VERSION+':source'),git('rev-parse',SOURCE+':source')
    plan=dict(protocol='full_LBeu_R69_v1',candidate=VERSION,candidate_source=candidate_tree,
        anchor=SOURCE,anchor_source=anchor_tree,programs=signatures,common_cfg=str(cfg),common_sha=sha(cfg),
        sequences=seq,qp=list(QPS),aggregation='PCHIP per component, then (6Y+U+V)/8; seven sequences equal weight',
        planned_commands=jobs)
    args.root.mkdir(parents=True,exist_ok=True);publish(args.root/'plan.json',json.dumps(plan,indent=2,ensure_ascii=False)+'\n')


def measure(encode_log,decode_log,frames,fps,project):
    md,rd=check_log(encode_log,frames,False,project)
    if md!=check_log(decode_log,frames,True,project)[0] or list(rd)!=list(range(frames)):
        raise ValueError('incomplete actual pictures or different independent decoder output')
    rate=sum(int(rd[i][0]) for i in rd)*fps/frames/1000
    quality=[sum(value(rd[i][c+1]) for i in rd)/frames for c in range(3)]
    pattern=r'^\s*'+str(frames)+r'\s+a\s+([0-9.]+)\s+(?:[0-9.]+\s+){4}([0-9a-fA-F]{16})\s+([0-9a-fA-F]{16})\s+([0-9a-fA-F]{16})'
    rows=re.findall(pattern,encode_log.read_text(),re.M)
    if len(rows)!=1:raise ValueError('missing native whole-sequence quality')
    shown,*hexq=rows[0];summary=[value(h) for h in hexq]
    if abs(float(shown)-rate)>0.000051 or any(abs(u-v)>1e-8 for u,v in zip(summary,quality)):
        raise ValueError('native summary and per-picture aggregation disagree')
    fingerprint=hashlib.sha256(json.dumps(sorted(md.items()),separators=(',',':')).encode()).hexdigest()
    pictures=[dict(poc=i,bits=int(rd[i][0]),Y=rd[i][1],U=rd[i][2],V=rd[i][3]) for i in rd]
    return dict(frames=frames,bitrate=rate,Y=summary[0],U=summary[1],V=summary[2]),fingerprint,pictures


def stage(attempt,job,title,stream,env,checkpoint_bin=None,checkpoint_seconds=900,initial_offset=0):
    receipt=attempt/(title+'_done.json')
    if receipt.exists():
        sealed=read_meta(receipt)
        if any(sha(attempt/k)!=v for k,v in sealed['files'].items()):raise ValueError('sealed stage output changed')
        return sealed
    resumable=[]
    if title=='encode' and checkpoint_bin is None:
        recipes=[p for p in attempt.glob('encode_*/checkpoints/session_*/plan.json')
                 if (p.parent.parent/'native_done.json').is_file() or any(p.parent.parent.glob('save_*/ok.json'))]
        if recipes:
            bins={Path(read_meta(p)['argv'][0]).parent for p in recipes}
            if len(bins)!=1:raise ValueError('native recovery tools differ for this point')
            checkpoint_bin=bins.pop()
    if checkpoint_bin and title=='encode':
        from ts_native_checkpoint import recoverable
        resumable=[p for p in attempt.glob('encode_*') if p.is_dir() and
                   (recoverable(p) or (p/'checkpoints/native_done.json').is_file())]
        if len(resumable)>1:raise ValueError('multiple checkpointed stages for this native encoder')
    step=resumable[0] if resumable else Path(tempfile.mkdtemp(prefix=title+'_',dir=attempt))
    cmd=list(job[title])
    stream=step/'stream.bin' if title=='encode' else stream
    cmd[cmd.index('-b')+1]=str(stream);log=step/(title+'.log');err=step/(title+'.stderr')
    meta=dict(command=cmd,environment=job['tool_environment'],cwd=job['cwd'],host=socket.gethostname(),affinity=sorted(os.sched_getaffinity(0)),
              boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip())
    if resumable:
        prior=read_meta(step/'plan.json')
        if any(prior[k]!=meta[k] for k in ('command','environment','cwd')):raise ValueError('native recovery plan changed')
        meta=prior
    else:
        publish(step/'plan.json',json.dumps(meta,indent=2)+'\n')
    sync_directory(attempt)
    if checkpoint_bin and title=='encode':
        from ts_native_checkpoint import run
        native=run(step,cmd,env,job['cwd'],checkpoint_bin,checkpoint_seconds,initial_offset)
        meta.update({k:native[k] for k in ('cpu','wall','timing_class','native_sessions','ordinary_timing_eligible')})
    else:
        with log.open('xb') as fp,err.open('xb') as ep:
            t=cpu();stamp=time.monotonic();subprocess.run(cmd,env=env,cwd=job['cwd'],stdout=fp,stderr=ep,check=True)
            meta['cpu']=cpu()-t;meta['wall']=time.monotonic()-stamp
    check_log(log,job['frames'],title=='decode',job['role']=='candidate')
    paths=[log,err,step/'plan.json']+([stream] if title=='encode' else [])
    sync_files(paths)
    meta.update(files={str(k.relative_to(attempt)):sha(k) for k in paths},log=str(log.relative_to(attempt)),stream=str(stream.relative_to(attempt)))
    publish(receipt,json.dumps(meta,indent=2)+'\n')
    return meta


def point(args,plan):
    jobs=[j for j in plan['planned_commands'] if (j['name'],j['qp'],j['role'])==(args.name,args.qp,args.role)]
    if len(jobs)!=1:raise ValueError('unregistered coding point')
    job=jobs[0];n=job['name'];role=job['role'];source=plan['sequences'][n];cfg=Path(plan['common_cfg'])
    if (sha(cfg)!=plan['common_sha'] or sha(Path(source['sequence_cfg']))!=source['cfg_sha'] or
            sha(Path(source['source']))!=source['source_sha']):raise ValueError('changed input or configuration')
    for k,b in [('encode','EncoderApp'),('decode','DecoderApp')]:
        if sha(Path(job[k][0]))!=plan['programs'][role][b]:raise ValueError('changed selected binary')
    dest=args.root/n/f'qp{args.qp}'/role;dest.mkdir(parents=True,exist_ok=True);plan_sha=sha(args.root/'plan.json')
    with (dest/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ok=dest/'ok.json'
        if ok.is_file():
            m=read_meta(ok)
            if m['plan_sha']!=plan_sha or any(sha(dest/m['attempt']/k)!=v for k,v in m['outputs'].items()):raise ValueError('existing full receipt changed')
            return
        identity=dict(plan_sha=plan_sha,name=n,role=role,qp=args.qp)
        attempts=[f.parent for f in dest.glob('attempt_*/identity.json') if read_meta(f)==identity]
        if len(attempts)>1:raise ValueError('multiple saved attempts for the same full point')
        sub=attempts[0] if attempts else Path(tempfile.mkdtemp(prefix='attempt_',dir=dest))
        publish(sub/'identity.json',json.dumps(identity,indent=2)+'\n')
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))};env.update(job['tool_environment'])
        enc=stage(sub,job,'encode',None,env,args.checkpoint_bin,args.checkpoint_seconds,args.checkpoint_initial_offset)
        # A recovered encode is immutable even if the decoder is interrupted or validation must be repeated.
        stream=sub/enc['stream'];dec=stage(sub,job,'decode',stream,env)
        metrics,checksum,pictures=measure(sub/enc['log'],sub/dec['log'],job['frames'],source['frame_rate'],role=='candidate')
        write_csv(sub/'pictures.csv',pictures)
        metrics.update(stream_bytes=stream.stat().st_size,encode_cpu=enc['cpu'],encode_wall=enc['wall'],decode_cpu=dec['cpu'],decode_wall=dec['wall'])
        outputs={**enc['files'],**dec['files'],**{k:sha(sub/k) for k in ('pictures.csv','identity.json','encode_done.json','decode_done.json')}}
        receipt=dict(plan_sha=plan_sha,attempt=sub.name,outputs=outputs,commands=dict(encode=enc['command'],decode=dec['command']),
                     env=job['tool_environment'],host=enc['host'],affinity=enc['affinity'],decoded_hash=checksum,metrics=metrics,
                     timing_environment={k:{f:v.get(f) for f in ('host','affinity','boot_id')} for k,v in [('encode',enc),('decode',dec)]},
                     timing_class={k:v.get('timing_class','normal') for k,v in [('encode',enc),('decode',dec)]})
        file=sub/'receipt.json';publish(file,json.dumps(receipt,indent=2)+'\n');os.link(file,ok);sync_directory(dest)



def report(args,plan):
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True);points=[];pairs=[];sequences=[];complete={};manifest=sha(args.root/'plan.json')
    for n,s in plan['sequences'].items():
        arms={q:{} for q in QPS}
        for q in QPS:
            for role in ('reference','candidate'):
                f=args.root/n/f'qp{q}'/role/'ok.json'
                if not f.is_file():continue
                m=read_meta(f);d=f.parent/m['attempt']
                if m['plan_sha']!=manifest or m['metrics']['frames']!=s['frames'] or any(sha(d/k)!=v for k,v in m['outputs'].items()):raise ValueError('invalid completed full point')
                arms[q][role]=m;points.append(dict(name=n,group=s['group'],qp=q,role=role,receipt=sha(f),**m['metrics'],
                    encode_timing_class=m.get('timing_class',{}).get('encode','normal'),decode_timing_class=m.get('timing_class',{}).get('decode','normal')))
            if len(arms[q])==2:
                old,new=(arms[q][role] for role in ('reference','candidate'))
                b,c=old['metrics'],new['metrics']
                normal=all(v.get('timing_class',{}).get('encode','normal')=='normal' for v in (old,new))
                pairs.append(dict(name=n,qp=q,delta_rate_pct=100*(c['bitrate']/b['bitrate']-1),encode_ratio=100*c['encode_cpu']/b['encode_cpu'] if normal else None,
                           decode_ratio=100*c['decode_cpu']/b['decode_cpu'],identical_reconstruction=old['decoded_hash']==new['decoded_hash'],
                           matched_host_cpu=old.get('host')==new.get('host') and old.get('affinity')==new.get('affinity'),
                           matched_recorded_boot=bool(old.get('timing_environment',{}).get('encode',{}).get('boot_id')) and
                             old.get('timing_environment')==new.get('timing_environment')))
        complete[n]=sum(len(v) for v in arms.values())
        if complete[n]==8:
            values={}
            for k in 'YUV':
                aa,bb=([(arms[q][role]['metrics'][k],arms[q][role]['metrics']['bitrate']) for q in QPS] for role in ('reference','candidate'))
                values[k]=bd_rate(aa,bb)[0]
            values['weighted']=(6*values['Y']+values['U']+values['V'])/8
            seq_pairs=[v for v in pairs if v['name']==n]
            sequences.append(dict(name=n,group=s['group'],**values,**{k:statistics.mean(v[k] for v in seq_pairs) if all(v[k] is not None for v in seq_pairs) else None for k in ('encode_ratio','decode_ratio')}))
    stamp=dict(plan=manifest,full_normal_points=sum(complete.values()),expected=56,complete_by_sequence=complete)
    if len(sequences)==7:
        stamp['seven_sequence_BD']={k:statistics.mean(v[k] for v in sequences) for k in ('Y','U','V','weighted')}
        stamp['aggregate_cpu_ratio']={kind:100*sum(p[kind+'_cpu'] for p in points if p['role']=='candidate')/sum(p[kind+'_cpu'] for p in points if p['role']=='reference') if all(p[kind+'_timing_class']=='normal' for p in points) else None for kind in ('encode','decode')}
        stamp['mean_point_time_ratio']={k:statistics.mean(p[k] for p in pairs) if all(p[k] is not None for p in pairs) else None for k in ('encode_ratio','decode_ratio')}
    stamp['ordinary_encode_timing_pairs']=sum(p['encode_ratio'] is not None for p in pairs)
    stamp['pairs_with_reconstruction_feedback']=[dict(name=p['name'],qp=p['qp']) for p in pairs if not p['identical_reconstruction']]
    if points:write_csv(out/'points.csv',points)
    if pairs:write_csv(out/'pairs.csv',pairs)
    if sequences:write_csv(out/'sequence_BD.csv',sequences)
    publish(out/'status.json',json.dumps(stamp,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('plan','point','report'))
    p.add_argument('--root',type=Path,default=ROOT/'runs/ts_r69_full_validation');p.add_argument('--videos',type=Path,default=Path('/home/zhy/videos'))
    p.add_argument('--reference',type=Path,default=Path('/home/zhy/HHI/HHI_TS_pred/build/retrained-cabac-20261211-verified/reference-bin'))
    p.add_argument('--archived-identity',type=Path,help='verified registration accompanying a portable Git source archive')
    p.add_argument('--candidate',type=Path,default=ROOT/'runs/ts_r69/native_v1')
    p.add_argument('--name',choices=sum(PANEL.values(),[]));p.add_argument('--qp',type=int,choices=QPS);p.add_argument('--role',choices=('reference','candidate'))
    p.add_argument('--checkpoint-bin',type=Path,help='verified local DMTCP bin directory for a recoverable native encoder; its timing is separate')
    p.add_argument('--checkpoint-seconds',type=int,default=900)
    p.add_argument('--checkpoint-initial-offset',type=int,choices=range(0,61),default=0)
    p.add_argument('--out',type=Path);a=p.parse_args();a.root=a.root.resolve()
    if a.checkpoint_bin:
        if a.action!='point' or a.checkpoint_seconds<30:p.error('native checkpoint stages require a point and an interval of at least 30 seconds')
        a.checkpoint_bin=a.checkpoint_bin.resolve()
    if a.action=='plan':prepare(a);return
    plan=read_meta(a.root/'plan.json')
    if a.action=='point':point(a,plan)
    else:
        if not a.out:raise ValueError('provide a fresh report directory')
        report(a,plan)


if __name__=='__main__':main()
