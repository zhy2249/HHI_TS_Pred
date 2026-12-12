#!/usr/bin/env python3
"""Read authoritative local process state for registered full points and distinguish signed stages from interrupted attempts."""
import argparse
import json
import os
from pathlib import Path

from ts_durable_result import publish_text
from ts_r20_window import ROOT,sha


def actual_processes(root,plan):
    found={};program_hash={}
    for proc in Path('/proc').iterdir():
        if not proc.name.isdecimal():continue
        try:
            args=[os.fsdecode(s) for s in (proc/'cmdline').read_bytes().split(b'\0') if s]
            loader=(proc/'exe').resolve()
            if args and Path(args[0]).name in ('EncoderApp','DecoderApp') and '-b' in args:
                stream=Path(args[args.index('-b')+1]);prog=loader;app=Path(args[0]).name
            elif loader.name=='mtcp_restart' and (proc/'comm').read_text().startswith('DMTCP:Encoder'):
                descriptors=[p.resolve() for p in (proc/'fd').iterdir()]
                streams=[p for p in descriptors if p.name=='stream.bin' and p.is_relative_to(root)]
                if not streams:continue
                if len(streams)!=1:raise ValueError('ambiguous restored encoder output')
                stream=streams[0];app='EncoderApp';recipe=stream.parent/'checkpoints/recipe.json'
                meta=json.loads(recipe.read_text());prog=Path(meta['command'][0])
                mappings=[l.split(maxsplit=5) for l in (proc/'maps').read_text().splitlines()]
                loader_sha=sha(loader);valid_loader=loader_sha==meta['toolchain']['bin/mtcp_restart']
                if not valid_loader:
                    current_boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
                    proof=ROOT/'runs/ts_recovery_20261212_boot/bounded_heap/verified.json'
                    if proof.is_file() and json.loads(proof.read_text())['loader']==loader_sha:
                        for session in recipe.parent.glob('session_*/plan.json'):
                            saved=json.loads(session.read_text());selected=saved.get('recovery_loader') or {}
                            if (saved['boot_id']==current_boot and selected.get('path')==str(loader) and
                                    selected.get('sha256')==loader_sha and selected.get('verified')==sha(proof)):
                                valid_loader=True;break
                if (not valid_loader or
                        not any(len(m)==6 and 'x' in m[1] and m[5]==str(prog) and int(m[4])==prog.stat().st_ino for m in mappings) or
                        stream.parent/'encode.log' not in descriptors):
                    raise ValueError('restored process lacks its registered executable mapping or output descriptors')
            else:continue
            if not stream.is_absolute():stream=(proc/'cwd').resolve()/stream
            try:relative=stream.relative_to(root)
            except ValueError:continue
            if len(relative.parts)<5:continue
            name,qp,role=relative.parts[:3]
            if role not in plan['programs'] or name not in plan['sequences']:continue
            key=(name,int(qp.removeprefix('qp')),role)
            if prog not in program_hash:program_hash[prog]=sha(prog)
            if program_hash[prog]!=plan['programs'][role][app]:raise ValueError('live full worker has the wrong program')
            if key in found:raise ValueError('multiple live workers for one formal arm')
            stage='encode' if app=='EncoderApp' else 'decode'
            step=stream.parent if stage=='encode' else next(p for p in sorted(stream.parent.parent.glob('decode_*/'),key=lambda d:d.stat().st_mtime,reverse=True))
            logfile=step/(stage+'.log')
            poc=-1;logged=0
            with logfile.open('r',errors='replace') as f:
                for line in f:
                    if line.startswith('POC '):
                        fields=line.split()
                        if len(fields)>1 and fields[1].isdigit():poc=int(fields[1]);logged+=1
            fields=(proc/'stat').read_text().split(') ',1)[1].split()
            hz=os.sysconf('SC_CLK_TCK')
            found[key]=dict(stage=stage,pid=int(proc.name),affinity=sorted(os.sched_getaffinity(int(proc.name))),source_binary=program_hash[prog],
                  cpu_seconds=(int(fields[11])+int(fields[12]))/hz,logged_pictures=logged,last_logged_poc=poc,stream=str(stream))
        except (FileNotFoundError,ProcessLookupError,PermissionError,StopIteration):
            continue
    return found


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT/'runs/ts_r69_full_validation')
    p.add_argument('--snapshot',type=Path);a=p.parse_args();root=a.root.resolve();file=root/'plan.json';plan=json.loads(file.read_text())
    live=actual_processes(root,plan);states=[];done=0;pending=0
    for j in plan['planned_commands']:
        name,qp,role=(j[k] for k in ('name','qp','role'));key=(name,qp,role);arm=root/name/f'qp{qp}'/role
        if (arm/'ok.json').exists():
            rc=json.loads((arm/'ok.json').read_text())
            if rc['plan_sha']!=sha(file):raise ValueError('different plan in completed full point')
            done+=1;states.append(dict(name=name,qp=qp,role=role,state='completed',receipt=sha(arm/'ok.json')));continue
        if key in live:
            states.append(dict(name=name,qp=qp,role=role,state='running',frames=j['frames'],**live[key]));continue
        attempts=list(arm.glob('attempt_*'))
        if attempts:
            stages=[f.relative_to(root).as_posix() for d in attempts for f in d.glob('*_done.json')]
            states.append(dict(name=name,qp=qp,role=role,state='no live codec at observation',signed_stages=stages))
        else:pending+=1
    res=dict(boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),plan=sha(file),planned=len(plan['planned_commands']),
        completed=done,running=len(live),pending_without_attempt=pending,observed=states)
    rendered=json.dumps(res,indent=2,ensure_ascii=False)+'\n'
    if a.snapshot:
        a.snapshot.parent.mkdir(parents=True,exist_ok=True);publish_text(a.snapshot,rendered)
    print(rendered,end='')


if __name__=='__main__':main()
