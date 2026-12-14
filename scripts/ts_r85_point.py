#!/usr/bin/env python3
"""One signed short RA or LB job. Stop before opening a stream outside the allowed durations."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import tempfile
import time

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text, sync_files
from ts_r20_window import ROOT, SOURCE, git, sha
from ts_fixed_workbook_analysis import CLASSES

FROZEN = 'ebe9fa1c1300bdfef39165a0980312919c74a628'
RESULTS = ROOT / 'docs/experiments/results'


def load(p):
    return json.loads(p.read_text())


def verify(folder):
    m = load(folder/'ok.json')
    path = folder/m['attempt']
    if any(sha(path/file) != h for file,h in m['outputs'].items()):
        raise ValueError(f'changed output in {path}')
    return m,path


def params(seq, config, frames, start, qp, videos):
    cls = CLASSES[seq]
    if config == 'RA':
        # Class C is primary, B is supplementary. Class D stays available
        # for reproducing diagnostic traces, never for acceptance averages.
        if cls not in 'BCD' or frames not in (33, 65):
            raise ValueError('local RA requires B/C or a D reference and 33 or 65 frames')
        kind = 'randomaccess'
    elif config == 'LB' and cls in 'BCE' and frames == 32:
        kind = 'lowdelay'
    else:
        raise ValueError('LB requires B/C/E and 32 frames')
    cwd = ROOT / f'scripts/HHI测试cfg/{config}eu'
    per = cwd/f'cfg/per-sequence/{seq}.cfg'
    cfgs = [cwd/f'cfg/encoder_{kind}_nx2High.cfg']
    if config=='RA' or cls=='B':
        cfgs.append(cwd/f'cfg/per-class/class{cls}_{kind}.cfg')
    cfgs.append(per)
    settings = dict(re.findall(r'^\s*(\w+)\s*:\s*([^\s#]+)', per.read_text(), re.M))
    src = videos/f'class{cls}'/settings['InputFile']
    stop = start + frames
    size = int(settings['SourceWidth'])*int(settings['SourceHeight'])
    if (start < 0 or stop > int(settings['FramesToBeEncoded']) or settings['InputChromaFormat'] != '420'
            or src.stat().st_size < size*stop*3//2*(1 if int(settings['InputBitDepth']) == 8 else 2)):
        raise ValueError('invalid window')
    flags = [arg for cfg in cfgs for arg in ('-c', str(cfg))]
    if config == 'RA':
        # Use one 32-POC GOP per 30 fps intra period, two at 50/60 fps.
        flags.append('--IntraPeriod='+str({30:32,50:64,60:64}[int(settings['FrameRate'])]))
    flags += ['-i',str(src),'-q',str(qp),'-f',str(frames),'--FrameSkip='+str(start),
              '--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-o',os.devnull]
    return cwd, flags, {str(k):sha(k) for k in [*cfgs,src]}


def run(cmd, out, name, cwd, env):
    begin = time.monotonic()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    with (out/f'{name}.log').open('xb') as log, (out/f'{name}.stderr').open('xb') as err:
        subprocess.run(cmd, stdout=log, stderr=err, cwd=cwd, env=env, check=True, timeout=14400)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return dict(cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
                wall=time.monotonic()-begin, peak_kib_cumulative=after.ru_maxrss)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('role',choices=['reference','r82','candidate','control'])
    p.add_argument('config',choices=['RA','LB'])
    p.add_argument('seq',choices=sorted(CLASSES))
    p.add_argument('start',type=int)
    p.add_argument('frames',type=int)
    p.add_argument('qp',type=int,choices=[22,27,32,37])
    p.add_argument('--bin',type=Path,required=True)
    p.add_argument('--expect-version',type=int,choices=(85,86,87,89,92,100,102,109,114,122,123,126,131,136,142),
                   help='require a specific built candidate profile on both endpoints')
    p.add_argument('--videos',type=Path,default=Path.home()/'videos')
    p.add_argument('--out',type=Path,default=ROOT/'runs/ts_r85/points')
    p.add_argument('--checkpoint-bin',type=Path,help='optional Linux DMTCP tools, not for timing')
    p.add_argument('--checkpoint-period',type=int,default=1200)
    p.add_argument('--checkpoint-offset',type=int,default=0)
    p.add_argument('--first-restore-seconds',type=int,
                   help='upper bound on the first save delay on a resumed native point')
    p.add_argument('--checkpoint-gzip',action='store_true',help='compress large native snapshots')
    a=p.parse_args()
    if a.checkpoint_bin and (a.role not in ('reference','r82') or
                             not 300<=a.checkpoint_period<=3600 or
                             not 0<=a.checkpoint_offset<a.checkpoint_period):
        p.error('invalid bounded reference checkpoint request')
    if a.expect_version and a.role!='candidate':
        p.error('--expect-version is only for the candidate')
    if a.checkpoint_gzip and not a.checkpoint_bin:
        p.error('compression requires --checkpoint-bin')
    if a.first_restore_seconds is not None and (not a.checkpoint_bin or not 60<=a.first_restore_seconds<=a.checkpoint_period):
        p.error('first restore delay needs a checkpoint runner and a value between 60 and the regular period')
    cwd,options,hashes=params(a.seq,a.config,a.frames,a.start,a.qp,a.videos.resolve())
    enc,dec=[a.bin.resolve()/k for k in ('EncoderApp','DecoderApp')]
    progs={k.name:sha(k) for k in (enc,dec)}
    if a.role=='reference':
        expected=load(RESULTS/'retrained_cabac_anchor_20261211.json')['build']['binaries']['reference']
        rev=SOURCE
    elif a.role=='r82':
        match=load(RESULTS/'r82_decoder_speed/joint_encoder.json')
        expected=dict(EncoderApp=match['encoder'],DecoderApp=match['decoder'])
        rev=FROZEN
    else:
        expected=load(a.bin.resolve()/'identity.json')['programs']
        rev=load(a.bin.resolve()/'identity.json')['revision']
    if progs!=expected:
        raise ValueError(f'program identity mismatch {a.bin}')
    case=a.out.resolve()/f'{a.config}_{a.seq}_s{a.start}_n{a.frames}_q{a.qp}'/a.role
    case.mkdir(exist_ok=True,parents=True)
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
    sig=dict(sequence=a.seq,configuration=a.config,start=a.start,frames=a.frames,qp=a.qp,
             flags=options,inputs=hashes,programs=progs,revision=rev,tree=git('rev-parse',rev+':source'),role=a.role)
    if a.role=='control':
        sig['encoder_env']={'TS_R82_MODE':'0'}
    with (case/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if (case/'ok.json').exists():
            previous,stored=verify(case)
            if previous['signature']!=sig:
                raise ValueError(f'different test already registered at {case}')
            if a.expect_version:
                require_profile(stored,a.config,a.expect_version)
            print('verified',case)
            return
        trial=None
        if a.checkpoint_bin:
            from ts_native_checkpoint import recoverable,run as checkpoint_run
            for step in sorted(case.glob('attempt_*'),reverse=True):
                done=(step/'checkpoints/native_done.json').is_file()
                images=recoverable(step)
                if done or images:
                    if load(step/'plan.json')['signature']!=sig:
                        raise ValueError('checkpoint belongs to different input or program')
                    recipe=load(step/'checkpoints/recipe.json')
                    if (recipe.get('compression')=='gzip')!=a.checkpoint_gzip:
                        # DMTCP restores the original process environment. Do not
                        # silently edit a signed recipe or throw away coded pictures.
                        if done or any(load(s/'ok.json')['recorded_pictures'] for s in images):
                            raise ValueError('use the compression setting of the saved encoding')
                        print('preserve pre-picture checkpoint with earlier compression',step,flush=True)
                        continue
                    if trial is not None:
                        raise ValueError('multiple independently recoverable attempts')
                    trial=step
        if trial is None:
            trial=Path(tempfile.mkdtemp(prefix='attempt_',dir=case))
        stream=trial/'stream.bin'
        encode=[str(enc),*options,'-b',str(stream)]
        decode=[str(dec),'-b',str(stream)]
        rec=dict(signature=sig,attempt=trial.name,encode=encode,decode=decode,cwd=str(cwd),
                 affinity=sorted(os.sched_getaffinity(0)),boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip())
        if (trial/'plan.json').is_file():
            prev=load(trial/'plan.json')
            if any(prev[key]!=rec[key] for key in ('encode','decode','cwd','signature','attempt')):
                raise ValueError('recovery would change the native recipe')
            rec=prev
        else:
            publish_text(trial/'plan.json',json.dumps(rec,indent=2,ensure_ascii=False)+'\n')
        print('running',trial,flush=True)
        if a.checkpoint_bin:
            enc_time=checkpoint_run(trial,encode,env,str(cwd),a.checkpoint_bin.resolve(),
                         a.checkpoint_period,a.checkpoint_offset,ts_project=a.role=='r82',max_seconds=14400,
                         compress=a.checkpoint_gzip,first_restore_seconds=a.first_restore_seconds)
            prior=[trial/k for k in ('decode.log','decode.stderr') if (trial/k).exists()]
            if prior:
                old=Path(tempfile.mkdtemp(prefix='prior_decode_',dir=trial))
                for src in prior:
                    src.rename(old/src.name)
        else:
            enc_time=run(encode,trial,'encode',cwd,{**env,**sig.get('encoder_env',{})})
        dec_time=run(decode,trial,'decode',cwd,env)
        real=a.role!='reference'
        pics,rd=check_log(trial/'encode.log',a.frames,False,real)
        read,_=check_log(trial/'decode.log',a.frames,True,real)
        if pics!=read:
            raise ValueError('picture mismatch')
        if a.config=='RA':
            table=Path(options[1]).read_text()
            order=[int(x) for x in re.findall(r'^Frame\d+\s*:\s*\w+\s+(\d+)',table,re.M)]
            if list(pics)!=[0]+[base+k for base in range(0,a.frames-1,32) for k in order]:
                raise ValueError('unexpected RA order')
        for label in ('encode','decode'):
            if a.role=='r82' and f'TS R82 {label}r compiled=1 enabled=1 mask=7' not in (trial/(label+'.log')).read_text():
                raise ValueError('R82 not active')
            if a.role=='candidate':
                text=(trial/(label+'.log')).read_text()
                if (f'TS R82 {label}r compiled=1 enabled=1 mask=7' not in text or
                    f'TS R85 {label}r compiled=1 enabled={int(a.config=="RA")}' not in text):
                    raise ValueError('wrong temporal profile')
            if a.role=='control':
                text=(trial/(label+'.log')).read_text()
                if (f'TS R82 {label}r compiled=1 enabled=0 mask=0' not in text or
                    f'TS R89 {label}r compiled=1 enabled=0' not in text):
                    raise ValueError('joint timing control is active')
        if a.expect_version:
            require_profile(trial,a.config,a.expect_version)
        outputs=[trial/k for k in ('plan.json','stream.bin','encode.log','encode.stderr','decode.log','decode.stderr')]
        sync_files(outputs)
        rec.update(outputs={k.name:sha(k) for k in outputs},times=dict(encode=enc_time,decode=dec_time),
                   vcl_log_bits=sum(int(t[0]) for t in rd.values()),file_bytes=stream.stat().st_size)
        publish_text(case/'ok.json',json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
        print('verified',case,rec['file_bytes'],rec['times'],flush=True)


def require_profile(folder,config,version):
    for label in ('encode','decode'):
        text=(folder/(label+'.log')).read_text()
        if f'TS R{version} {label}r compiled=1 enabled={int(config=="RA")}' not in text:
            raise ValueError(f'R{version} syntax mismatch')
        if any(f'TS R{v} {label}r compiled=1 enabled=1' in text
               for v in (85,86,87,89,92,100,102,109,114,122,123,126,131,136,142) if v>version):
            raise ValueError('a later profile was active')
        if version>=109 and (f'TS R102 {label}r compiled=1 enabled=0' not in text or
            any(f'TS R{v} {label}r compiled=1 enabled={int(config=="RA")}' not in text
                for v in (85,86,87,89,92,100,109))):
            raise ValueError('R109 and later require the full R100 correction and no R102 midpoint')
        if version>=122 and f'TS R114 {label}r compiled=1 enabled={int(config=="RA")}' not in text:
            raise ValueError('R122 requires R114 on reordered pictures')
        if version>=123 and f'TS R122 {label}r compiled=1 enabled={int(config=="RA")}' not in text:
            raise ValueError('R123 requires R122 on reordered pictures')
        if version>=126 and f'TS R123 {label}r compiled=1 enabled={int(config=="RA")}' not in text:
            raise ValueError('R126 requires R123 on reordered pictures')
        if version>=131 and f'TS R126 {label}r compiled=1 enabled={int(config=="RA")}' not in text:
            raise ValueError('R131 requires R126 on reordered pictures')
        if version>=136 and f'TS R131 {label}r compiled=1 enabled={int(config=="RA")}' not in text:
            raise ValueError('R136 requires R131 on reordered pictures')
        if version>=142 and f'TS R136 {label}r compiled=1 enabled={int(config=="RA")}' not in text:
            raise ValueError('R142 requires R136 on reordered pictures')


if __name__=='__main__':
    main()
