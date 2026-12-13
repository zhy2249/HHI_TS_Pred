#!/usr/bin/env python3
"""Bounded WSL/Windows load samples with per-codec CPU, resident-memory peaks and durable checkpoint event times."""
import argparse
import json
import os
from pathlib import Path
import re
import time

ROOT=Path(__file__).resolve().parents[1]
DEFAULT=ROOT/'runs/ts_resource_monitor'


def append(path,item):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_APPEND,0o644)
    try:
        data=(json.dumps(item,separators=(',',':'),ensure_ascii=False)+'\n').encode()
        if os.write(fd,data)!=len(data):raise OSError('incomplete resource sample')
        os.fsync(fd)
    finally:os.close(fd)


def bootid():
    return Path('/proc/sys/kernel/random/boot_id').read_text().strip()


def records(path):
    if not path.is_file():return []
    rows=[]
    with path.open('rb') as stream:
        for line in stream:
            if line.endswith(b'\n'):rows.append(json.loads(line))
    return rows


def summary(directory):
    samples=records(directory/'samples.jsonl');events=records(directory/'checkpoints.jsonl')
    if not samples:return None
    jobs={};pending=set();writes=set();max_write=0;max_checkpoint=0
    for event in events:
        k=(event['job'],event['session'])
        if event['phase']=='request':pending.add(k);writes.add(k)
        elif event['phase']=='image_finalized':writes.discard(k)
        elif event['phase']=='end':writes.discard(k);pending.discard(k)
        max_write=max(max_write,len(writes));max_checkpoint=max(max_checkpoint,len(pending))
    for s in samples:
        for t in s['tasks'].values():
            k=t['job'];row=jobs.setdefault(k,dict(cpu_pct=[],peak_mib=0,first_poc=None,last_poc=None))
            row['peak_mib']=max(row['peak_mib'],t['peak_mib'])
            if t.get('cpu_pct') is not None:row['cpu_pct'].append(t['cpu_pct'])
            if t.get('last_poc') is not None:
                if row['first_poc'] is None:row['first_poc']=t['last_poc']
                row['last_poc']=t['last_poc']
    import statistics
    for row in jobs.values():
        vals=row.pop('cpu_pct');row['median_cpu_pct']=round(statistics.median(vals),2) if vals else None
    vals=[s['cpu_pct'] for s in samples if s['cpu_pct'] is not None]
    return dict(boot=directory.name,samples=len(samples),first_ts=samples[0]['ts'],last_ts=samples[-1]['ts'],
        min_available_mib=min(s['available_mib'] for s in samples),last_available_mib=samples[-1]['available_mib'],
        largest_simultaneous_rss_mib=round(max(sum(t['rss_mib'] for t in s['tasks'].values()) for s in samples),1),
        median_system_cpu_pct=round(statistics.median(vals),2) if vals else None,max_encoders=max(s['encoders'] for s in samples),
        max_compilers=max(s['compilers'] for s in samples),max_decoders=max(s['decoders'] for s in samples),
        oom_kill_delta=(samples[-1].get('oom_kills',0)-samples[0].get('oom_kills',0)),jobs=jobs,
        checkpoint_requests=sum(x['phase']=='request' for x in events),max_image_generation_overlap=max_write if events else None,
        max_checkpoint_including_seal=max_checkpoint if events else None,unclosed_requests=len(pending),last_sample=samples[-1]['ts'])


def checkpoint_spacing():
    from ts_durable_result import publish_text
    current=DEFAULT/bootid();current.mkdir(parents=True,exist_ok=True);f=current/'adjustment.json'
    if f.exists():return json.loads(f.read_text())['spacing_seconds']
    older=[p.parent for p in DEFAULT.glob('*/samples.jsonl') if p.parent!=current and p.parent.name!='windows']
    predecessor=max(older,key=lambda p:(p/'samples.jsonl').stat().st_mtime) if older else None
    prior=summary(predecessor) if predecessor else None;last=0
    if predecessor and (predecessor/'adjustment.json').is_file():
        last=json.loads((predecessor/'adjustment.json').read_text())['spacing_seconds']
    if prior is None:
        new=last;reason='first monitored boot'
    elif prior['max_image_generation_overlap'] is not None and prior['max_image_generation_overlap']>=2:
        new=last+2 if last<8 else 7;reason='observed concurrent checkpoint requests; test nearby first-checkpoint spacing'
    else:
        new=last-1 if last>=3 else last+1
        reason='one-second neighbouring spacing comparison; available samples do not identify a cause of disconnection'
    record=dict(boot=bootid(),spacing_seconds=new,previous_seconds=last,reason=reason,
        parameter='one first-checkpoint offset per lane ordinal',previous=prior,established_disconnect_cause=None)
    publish_text(f,json.dumps(record,indent=2)+'\n');return new


def checkpoint_event(step,session,phase,**fields):
    parts=step.relative_to(ROOT/'runs').parts
    append(DEFAULT/bootid()/'checkpoints.jsonl',dict(ts=time.time(),mono=time.monotonic(),phase=phase,
        job='/'.join(parts[:4]),attempt=step.name,session=session.name,**fields))


def kb_fields(file):
    return {k:int(v) for k,v in re.findall(r'^(\w+):\s+(\d+) kB',file.read_text(),re.M)}


def linux_sample():
    stat=list(map(int,Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
    mem=kb_fields(Path('/proc/meminfo'));tasks={};codec_writers=[];encoder_count=decoder_count=compile_count=0
    hz=os.sysconf('SC_CLK_TCK')
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            name=(proc/'comm').read_text().strip()
            codec=name in ('EncoderApp','DecoderApp') or name.startswith('DMTCP:Encoder')
            compiler=name in ('cc1plus','cc1','clang','clang++','lto1','ld','ld.lld')
            if not codec and not compiler:continue
            if codec:
                links=[os.readlink(fd) for fd in (proc/'fd').iterdir()]
                selected=[Path(p) for p in links if p.startswith(str(ROOT/'runs')+'/') and p.endswith('.bin')]
                if not selected:continue
                parts=selected[0].relative_to(ROOT/'runs').parts;key='/'.join(parts[:4])
                if any('.dmtcp' in p and ('temp' in p or '.tmp' in p) for p in links):codec_writers.append(key)
                if name=='DecoderApp':decoder_count+=1
                else:encoder_count+=1
            else:
                cwd=Path(os.readlink(proc/'cwd'))
                if not cwd.is_relative_to(ROOT):continue
                compile_count+=1;key='compile/'+cwd.relative_to(ROOT).as_posix().split('/')[0]
            pstat=(proc/'stat').read_text().rsplit(')',1)[1].split();vals=kb_fields(proc/'status')
            picture=None
            if codec and name!='DecoderApp':
                log=selected[0].parent/'encode.log'
                if log.is_file():
                    with log.open('rb') as data:
                        data.seek(max(0,log.stat().st_size-4096));last=re.findall(rb'^POC\s+(\d+)\s',data.read(),re.M)
                    if last:picture=int(last[-1])
            tasks[proc.name+'/'+pstat[19]]=dict(job=key,kind=name,last_poc=picture,cpu_s=(int(pstat[11])+int(pstat[12]))/hz,
                    rss_mib=round(vals.get('VmRSS',0)/1024,1),peak_mib=round(vals.get('VmHWM',0)/1024,1))
        except (PermissionError,ProcessLookupError,FileNotFoundError):continue
    psi=Path('/proc/pressure/memory').read_text();vm=Path('/proc/vmstat').read_text()
    return dict(cpu_total=sum(stat),cpu_idle=stat[3]+stat[4],available_mib=round(mem['MemAvailable']/1024,1),
        total_mib=round(mem['MemTotal']/1024,1),dirty_mib=round((mem.get('Dirty',0)+mem.get('Writeback',0))/1024,1),
        oom_kills=int(re.search(r'^oom_kill (\d+)$',vm,re.M)[1]),pressure_full_10=float(re.search(r'^full avg10=(\S+)',psi,re.M)[1]),
        encoders=encoder_count,decoders=decoder_count,compilers=compile_count,open_image_writers=codec_writers,tasks=tasks)


def win_sample(roots):
    import psutil
    memory=psutil.virtual_memory();cpu=psutil.cpu_times();tasks={};vm=None;parents=[]
    for d in roots:
        pid=d/'pid.txt'
        if pid.is_file():
            try:
                worker=psutil.Process(int(pid.read_text()))
                if str(d/'ts_r82_win_worker.py').casefold() in ' '.join(worker.cmdline()).casefold():parents.extend(worker.children(recursive=True))
            except (OSError,ValueError,psutil.Error):pass
    for p in psutil.process_iter(['name']):
        if (p.info['name'] or '').lower().startswith('vmmem'):
            try:vm=round(p.memory_info().rss/2**20,1)
            except psutil.Error:pass
    categories={'cl.exe':'compile','link.exe':'compile','encoderapp.exe':'encode','decoderapp.exe':'decode'}
    for p in parents:
        try:
            name=p.name().lower()
            if name not in categories:continue
            m=p.memory_info();t=p.cpu_times();tasks[f'{p.pid}/{p.create_time()}']=dict(job=categories[name],kind=name,cpu_s=t.user+t.system,
                rss_mib=round(m.rss/2**20,1),peak_mib=round(m.peak_wset/2**20,1))
        except psutil.Error:pass
    return dict(cpu_total=cpu.user+cpu.system+cpu.idle,cpu_idle=cpu.idle,available_mib=round(memory.available/2**20,1),
        total_mib=round(memory.total/2**20,1),vmmem_mib=vm,encoders=sum(t['job']=='encode' for t in tasks.values()),
        decoders=sum(t['job']=='decode' for t in tasks.values()),compilers=sum(t['job']=='compile' for t in tasks.values()),tasks=tasks)


def run(out,deadline,period,roots,once):
    windows=os.name=='nt';boot='windows' if windows else bootid();out=out/boot;out.mkdir(parents=True,exist_ok=True)
    lock=(out/'sampler.lock').open('a+b')
    if windows:
        import msvcrt
        lock.seek(0)
        try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:return
    else:
        import fcntl
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return
    prev=None;prev_mono=None
    while time.time()<=deadline:
        mono=time.monotonic();sample=win_sample(roots) if windows else linux_sample()
        raw={k:t['cpu_s'] for k,t in sample['tasks'].items()}
        if prev:
            den=sample['cpu_total']-prev[0]
            sample['cpu_pct']=round(100*(1-(sample['cpu_idle']-prev[1])/den),2) if den>0 else None
            for k,t in sample['tasks'].items():
                t['cpu_pct']=round(100*(raw[k]-prev[2][k])/(mono-prev_mono),2) if k in prev[2] else None
        else:sample['cpu_pct']=None
        prev=(sample.pop('cpu_total'),sample.pop('cpu_idle'),raw);prev_mono=mono
        append(out/'samples.jsonl',dict(ts=time.time(),mono=mono,**sample))
        if once:break
        time.sleep(max(0,min(period-(time.monotonic()-mono),deadline-time.time())))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,default=DEFAULT)
    p.add_argument('--deadline',type=float);p.add_argument('--seconds',type=float,default=600);p.add_argument('--period',type=float,default=10)
    p.add_argument('--windows-root',action='append',type=Path,default=[]);p.add_argument('--once',action='store_true');a=p.parse_args()
    if a.period<2 or not 0<a.seconds<=21600:p.error('bounded monitoring requires 2+ second samples and at most six hours')
    run(a.out.resolve(),min(a.deadline or float('inf'),time.time()+a.seconds),a.period,a.windows_root,a.once)
