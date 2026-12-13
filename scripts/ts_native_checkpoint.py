"""Preserve a native encoder's memory image and its owned output files across local WSL restarts."""
import json
import fcntl
import os
from pathlib import Path
import resource
import shutil
import subprocess
import tempfile
import time

from ts_durable_result import publish_text, sync_directory, sync_files
from ts_r20_window import ROOT, sha
from ts_resource_watch import checkpoint_event


OUTPUTS = ('encode.log', 'encode.stderr', 'stream.bin')


def save_json(path, value):
    publish_text(path, json.dumps(value, indent=2, ensure_ascii=False)+'\n')


def load_json(path):
    return json.loads(path.read_text())


def saves(step):
    return sorted(p for p in (step/'checkpoints').glob('save_*') if (p/'ok.json').is_file())


def failed_images(step):
    excluded=set()
    for f in (step/'checkpoints').glob('session_*/failed.json'):
        m=load_json(f)
        if m['returncode']==-11 and m.get('loader') and m.get('restored_from'):
            excluded.add(m['restored_from'])
    return excluded


def recoverable(step):
    bad=failed_images(step)
    return [p for p in saves(step) if p.name not in bad and (p/load_json(p/'ok.json')['image']).is_file()]


def fingerprint(path):
    info=path.stat()
    return info.st_ino, info.st_mtime_ns, info.st_size


def libraries(bindir):
    files = [bindir/n for n in ('dmtcp_launch','dmtcp_restart','dmtcp_command','mtcp_restart','dmtcp_coordinator')]
    files.extend(sorted((bindir.parent/'lib/dmtcp').glob('*.so')))
    return {str(f.relative_to(bindir.parent)):sha(f) for f in files}


def proc_cpu(pid):
    stat=Path(f'/proc/{pid}/stat').read_text().rsplit(')',1)[1].split()
    return (int(stat[11])+int(stat[12])) / os.sysconf('SC_CLK_TCK')


def child_cpu():
    t=resource.getrusage(resource.RUSAGE_CHILDREN)
    return t.ru_utime+t.ru_stime


def restart_tools(bindir,original):
    helper=bindir.parent.parent/'bounded_heap'
    if not (helper/'verified.json').is_file():
        helper=ROOT/'runs/ts_recovery_20261212_boot/bounded_heap'
    verified=helper/'verified.json'
    if not verified.is_file():return bindir,None
    result=load_json(verified);patched=helper/'tools/bin';actual=libraries(patched)
    if (set(actual)!=set(original) or {k for k in original if original[k]!=actual[k]}!={'bin/mtcp_restart'} or
            actual['bin/mtcp_restart']!=result['loader'] or
            any(sha(helper/k)!=v for k,v in result['files'].items())):
        raise ValueError('different kernel heap restarter or diagnostic')
    return patched,dict(path=str(patched/'mtcp_restart'),sha256=result['loader'],verified=sha(verified))


def copy_visible(src, dst):
    with src.open('rb') as reader, dst.open('xb') as writer:
        remaining=os.fstat(reader.fileno()).st_size
        while remaining:
            block=reader.read(min(1<<20,remaining))
            if not block:
                raise ValueError(f'encoder output shrank during checkpoint: {src}')
            writer.write(block)
            remaining-=len(block)


def save_checkpoint(step, session, control, port, proc, previous_cpu, previous_wall, started):
    area=step/'checkpoints';images=area/'images'
    def generations():
        return {p:fingerprint(p) for p in images.glob('ckpt_EncoderApp_*.dmtcp')}
    prior=generations()
    cmd=[str(control),'--coord-port',port.read_text().strip(),'-bc']
    with (session/'checkpoint_commands.log').open('ab') as trace:
        result=subprocess.run(cmd,stdout=trace,stderr=subprocess.STDOUT,timeout=150)
    if result.returncode and proc.poll() is not None:
        return
    result.check_returncode()
    deadline=time.monotonic()+180
    while True:
        now=generations()
        fresh=[p for p,val in now.items() if prior.get(p)!=val]
        if len(fresh)==1 and (images/'dmtcp_restart_script.sh').is_file():
            break
        if proc.poll() is not None:
            return
        if time.monotonic()>=deadline:
            raise TimeoutError('no newly finalized native process image')
        time.sleep(0.25)
    if any(p.is_dir() and any(p.iterdir()) for p in images.glob('ckpt_*_files')):
        raise ValueError('codec acquired extra checkpoint files outside the verified single-ELF profile')
    checkpoint_event(step,session,'image_finalized',pid=proc.pid,image_bytes=fresh[0].stat().st_size)
    saved=area/f'save_{time.time_ns():020d}';saved.mkdir()
    image=saved/fresh[0].name
    os.link(fresh[0],image)
    for name in OUTPUTS:
        copy_visible(step/name,saved/name)
    sync_files([image,*(saved/name for name in OUTPUTS)])
    if proc.poll() is not None:
        return
    meta=dict(toolchain=sha(area/'recipe.json'),session=session.name,image=image.name,image_sha=sha(image),
              files={k:sha(saved/k) for k in OUTPUTS},native_command=sha(step/'plan.json'),
              recorded_pictures=sum(l.startswith(b'POC ') for l in (saved/'encode.log').read_bytes().splitlines()),
              active_cpu_at_seal=previous_cpu+proc_cpu(proc.pid),active_wall_at_seal=previous_wall+time.monotonic()-started)
    save_json(saved/'ok.json',meta);sync_directory(area)
    # Only these generated working copies rotate. Their identifiers and receipts remain.
    preserved=set(recoverable(step)[-2:])
    bad=failed_images(step)
    preserved.update([p for p in saves(step) if p.name in bad][-1:])
    for old in (p for p in saves(step) if p not in preserved):
        oldmeta=load_json(old/'ok.json')
        for name in (*OUTPUTS,oldmeta['image']):
            (old/name).unlink(missing_ok=True)
        sync_directory(old)


def restore(step, saved, session):
    area=step/'checkpoints'
    m=load_json(saved/'ok.json');image=saved/m['image']
    if (m['toolchain']!=sha(area/'recipe.json') or m['native_command']!=sha(step/'plan.json') or
            sha(image)!=m['image_sha'] or any(sha(saved/k)!=v for k,v in m['files'].items())):
        raise ValueError('native checkpoint, input identity or output snapshot changed')
    backup=session/'before_restore'
    backup.mkdir()
    for name in OUTPUTS:
        target=step/name
        if target.exists():
            target.rename(backup/name)
        shutil.copyfile(saved/name,target)
    sync_files(step/k for k in OUTPUTS);sync_directory(backup)
    return image,m


def run(step, command, env, cwd, bindir, interval, initial_offset=0, ts_project=None, max_seconds=None,
        compress=False, first_restore_seconds=None):
    area=step/'checkpoints'
    area.mkdir(exist_ok=True)
    images=area/'images';images.mkdir(exist_ok=True)
    checked=ROOT/'docs/experiments/results/r69_joint/recovery/encoder_checkpoint.json'
    test=load_json(checked)
    chain=libraries(bindir)
    if (test['restored_pictures']!=32 or not test['all_native_bits_hex_psnr_md5_equal'] or
            any(chain['bin/'+k]!=v for k,v in test['build'].items())):
        raise ValueError('checkpoint package does not match the verified native codec restart')
    recipe=dict(toolchain=chain,probe=sha(checked),command=command,cwd=cwd,
                method='regular files opened within the instrumented process, single native EncoderApp image')
    if compress:
        recipe['compression']='gzip'
    save_json(area/'recipe.json',recipe)
    complete=area/'native_done.json'
    if complete.is_file():
        result=load_json(complete)
        if any(sha(step/k)!=v for k,v in result['files'].items()):
            raise ValueError('completed native recovery stage changed')
        return result
    session=Path(tempfile.mkdtemp(prefix='session_',dir=area))
    port=session/'port';previous_cpu=previous_wall=0.0;latest=recoverable(step)
    options=['--new-coordinator','--coord-port','0','--port-file',str(port),'--ckptdir',str(images),'-i','0']
    env={k:v for k,v in env.items() if not k.startswith('DMTCP_')}
    env['DMTCP_GZIP']='1' if compress else '0'
    # The restarted coordinator reads its script directory from the process
    # environment, independently of the worker's --ckptdir argument.
    env['DMTCP_CHECKPOINT_DIR']=str(images)
    loader=None
    if latest:
        image,m=restore(step,latest[-1],session)
        active_bin,loader=restart_tools(bindir,chain)
        argv=[str(active_bin/'dmtcp_restart'),*options,str(image)]
        previous_cpu,previous_wall=m['active_cpu_at_seal'],m['active_wall_at_seal']
    else:
        if any((step/k).exists() for k in OUTPUTS):
            raise ValueError('new native stage requires fresh owned output files')
        redirection='out=$1; err=$2; shift 2; exec "$@" >"$out" 2>"$err"'
        argv=[str(bindir/'dmtcp_launch'),*options,'/bin/sh','-c',redirection,'codec',str(step/'encode.log'),
              str(step/'encode.stderr'),*command]
    delay=(min(interval,150) if not latest else interval)+initial_offset
    if latest and first_restore_seconds is not None:
        delay=min(delay,first_restore_seconds)
    save_json(session/'plan.json',dict(argv=argv,boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
              affinity=sorted(os.sched_getaffinity(0)),restored_from=latest[-1].name if latest else None,recovery_loader=loader,
              interval_seconds=interval,initial_offset_seconds=initial_offset,max_seconds=max_seconds,
              first_save_delay=delay,compression=env['DMTCP_GZIP']))
    t=child_cpu();started=time.monotonic()
    with (session/'tool.log').open('xb') as trace:
        proc=subprocess.Popen(argv,cwd=cwd,env=env,stdin=subprocess.DEVNULL,stdout=trace,stderr=subprocess.STDOUT)
        try:
            while True:
                try:
                    if max_seconds is not None:
                        delay=min(delay,max(1,max_seconds-(time.monotonic()-started)))
                    code=proc.wait(timeout=delay)
                    break
                except subprocess.TimeoutExpired:
                    with (ROOT/'runs/.ts_checkpoint_writer.lock').open('a') as lock:
                        fcntl.flock(lock,fcntl.LOCK_EX)
                        if proc.poll() is None:
                            checkpoint_event(step,session,'request',pid=proc.pid)
                            try:
                                save_checkpoint(step,session,bindir/'dmtcp_command',port,proc,previous_cpu,previous_wall,started)
                            finally:
                                checkpoint_event(step,session,'end',pid=proc.pid)
                    if max_seconds is not None and time.monotonic()-started>=max_seconds and proc.poll() is None:
                        raise TimeoutError('native stage hit its bounded time limit after checkpoint')
                    # Short early checkpoints protect work during repeated kernel restarts.
                    # After ten uninterrupted minutes, reduce sustained storage traffic.
                    delay=max(interval,300) if time.monotonic()-started>=600 else interval
            if code:
                save_json(session/'failed.json',dict(returncode=code,restored_from=latest[-1].name if latest else None,
                    loader=loader,boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()))
                raise subprocess.CalledProcessError(code,argv)
        finally:
            if proc.poll() is None:
                proc.terminate();proc.wait(timeout=60)
    sync_files(step/k for k in OUTPUTS)
    result=dict(cpu=previous_cpu+child_cpu()-t,wall=previous_wall+time.monotonic()-started,
                timing_class='checkpoint_instrumented',native_sessions=len(list(area.glob('session_*'))),
                latest_restore=latest[-1].name if latest else None,ordinary_timing_eligible=False,
                files={k:sha(step/k) for k in OUTPUTS})
    # A coordinator can intentionally stop an application with a zero exit status.
    # The calling stage verifies all pictures and the final native summary independently.
    from check_bugfix_anchor import check_log
    amount=int(command[command.index('-f')+1])
    if ts_project is None:
        ts_project=any(env.get(k)=='7' for k in ('TS_R69_MODE','TS_R82_MODE'))
    check_log(step/'encode.log',amount,False,ts_project)
    save_json(complete,result)
    return result
