"""Full-length handoff for the registered LBeu C/E panel. Run only at the user's request."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import NamedTemporaryFile

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from batch_test import _build_basename_index, _read_frames_from_cfg, _read_inputfile_from_cfg

ROUND='ts_r19_full'
BASE='encoder_lowdelay_nx2High.cfg'
ROLES=('Current','R19')
FRAMES={'BasketballDrill':500,'BQMall':600,'PartyScene':500,'RaceHorsesC':300,
        'FourPeople':600,'Johnny':600,'KristenAndSara':600}
QPS=(22,27,32,37)
POINTS={f'{name}_Q{q}' for name in FRAMES for q in QPS}
CONFIG=ROOT/'scripts/HHI测试cfg/LBeu/cfg'


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as file:
        for part in iter(lambda:file.read(4<<20),b''):
            h.update(part)
    return h.hexdigest()


def write_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
        json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
        f.flush();os.fsync(f.fileno())
    os.replace(f.name,path)


def freeze(path,data):
    if path.exists():
        if json.loads(path.read_text(encoding='utf-8'))!=data:
            raise ValueError(f'different inputs already registered in {path.parent}')
    else:
        write_json(path,data)


def environment(role):
    env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
    env['TS_FIXED_PREDICTOR']='current'
    if role=='R19':
        env.update(TS_R19_MASK='5',TS_R19_SHADOW='0',TS_R19_STATS='0')
    return env


def signatures(programs):
    manifest=json.loads((programs/'release.json').read_text(encoding='utf-8'))
    for role in ROLES:
        for app,expected in manifest['programs'][role].items():
            if digest(programs/role/app)!=expected:
                raise ValueError(f'program identity changed: {role}/{app}')
        result=subprocess.run([str(programs/role/'EncoderApp'),'--help'],env=environment(role),
                              capture_output=True,text=True)
        banner='EXPERIMENT: TS_FIXED_PREDICTOR=current; syntax=experimental-v1'
        if result.returncode not in (0,1) or banner not in result.stdout or 'NextSoftware2' not in result.stdout:
            raise ValueError(f'invalid {role} encoder startup')
        active='TS R19 version=owner-lattice-v1 mask=5 compiled=5 role=apply stats=0 syntax=current signal-bits=0'
        if (active in result.stdout)!=(role=='R19'):
            raise ValueError(f'wrong R19 role for {role}')
    return manifest


def conditions(inputs,config_files):
    index=_build_basename_index(inputs)
    videos={}
    for name,frames in FRAMES.items():
        cfg=config_files[f'per-sequence/{name}.cfg']
        if _read_frames_from_cfg(cfg)!=frames:
            raise ValueError(f'unexpected full length: {cfg}')
        fields={k.strip():v.partition('#')[0].strip() for line in cfg.read_text(encoding='utf-8').splitlines()
                if not line.lstrip().startswith('#') and ':' in line for k,v in [line.split(':',1)]}
        if fields['FrameSkip']!='0' or fields['InputBitDepth']!='8' or fields['InputChromaFormat']!='420':
            raise ValueError(f'unexpected input format: {cfg}')
        filename=_read_inputfile_from_cfg(cfg)
        path=index.get(Path(filename).name) if filename else None
        if path is None or not path.is_file():
            raise ValueError(f'missing full input {filename} beneath {inputs}')
        if path.stat().st_size < frames*int(fields['SourceWidth'])*int(fields['SourceHeight'])*3//2:
            raise ValueError(f'video too short: {path}')
        videos[name]={'file':str(path.resolve()),'frames':frames,'bytes':path.stat().st_size,'sha256':digest(path)}
    return videos


def local(args,plan):
    expected={(n,q,frames) for n,frames in FRAMES.items() for q in QPS}
    for role in ROLES:
        out=args.out/role
        cmd=[sys.executable,str(ROOT/'scripts/batch_test.py'),'--run','LBeu:C,E','--full-sequence','--qps','22,27,32,37',
             '--jobs',str(args.jobs),'--no-recon','--decode-md5','--no-xlsm-report','--fixed-predictors','current',
             '--extra-args=--PrintHexPSNR=1 --SEIDecodedPictureHash=1','--input-dir',str(args.input_dir),
             '--encoder',str(args.programs/role/'EncoderApp'),'--decoder',str(args.programs/role/'DecoderApp'),
             '--out-dir',str(out)]
        test=subprocess.run([*cmd,'--dry-run'],cwd=ROOT,env=environment(role),capture_output=True,text=True,check=True)
        rows=re.findall(r'^- current__LBeu_(\w+) QP(\d+): .*?, frames=(\d+), decode-md5=on',test.stdout,re.M)
        if len(rows)!=28 or {(s,int(q),int(f)) for s,q,f in rows}!=expected:
            raise ValueError(f'incomplete {role} dry-run')
        out.mkdir(exist_ok=True,parents=True)
        (out/'preflight.log').write_text(test.stdout,encoding='utf-8')
        write_json(out/'command.json',dict(command=cmd,encoder=plan['programs'][role]['EncoderApp'],
                                          decoder=plan['programs'][role]['DecoderApp']))
        if not args.dry_run:
            subprocess.run(cmd,cwd=ROOT,env=environment(role),check=True)
    print('local full-frame grid:',len(expected)*2,'points;',sum(FRAMES.values())*8,'pictures')


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--backend',choices=('pss','local'),default='pss')
    p.add_argument('--dry-run',action='store_true')
    p.add_argument('--rebuild',action='store_true',help='rebuild the candidate from the shipped offline source before running')
    p.add_argument('--retry-failed',action='store_true',help='PSS: requeue terminal points without a passing chart row')
    p.add_argument('--input-dir',type=Path,default=os.environ.get('R19_INPUT_DIR'))
    p.add_argument('--site',type=Path,default=ROOT/'scripts/test_europe_5x')
    p.add_argument('--programs',type=Path,default=ROOT/'bin'/ROUND)
    p.add_argument('--out',type=Path)
    p.add_argument('--jobs',type=int,default=1,help='local native jobs in parallel')
    args=p.parse_args(argv)
    args.programs=args.programs.resolve()
    args.site=args.site.resolve()
    if args.jobs<1:p.error('positive worker count required')
    if args.rebuild:
        from ts_r19.rebuild import main as rebuild
        rebuilt=ROOT/'build'/ROUND/'programs'
        rebuild(['--output',str(rebuilt),'--reference',str(args.programs),'--jobs',str(args.jobs)])
        args.programs=rebuilt
    if args.retry_failed and (args.dry_run or args.backend!='pss'):
        p.error('--retry-failed requires a PSS run')
    if args.backend=='pss':
        from ts_r19 import station
        if args.input_dir is None:
            args.input_dir=station.source_directory(args.site)
    args.input_dir=(args.input_dir or Path.home()/'videos').expanduser().resolve()
    if not args.input_dir.is_dir():p.error(f'missing video directory {args.input_dir}')
    default_out=(ROOT.parent.parent/'zhy'/ROUND) if args.backend=='pss' else ROOT/'runs'/ROUND
    args.out=(args.out or default_out).expanduser().resolve()
    if args.dry_run:args.out=args.out/'preflight'
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/'.r19.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        release=signatures(args.programs)
        files={rel:CONFIG/rel for rel in [BASE,*[f'per-sequence/{n}.cfg' for n in FRAMES]]}
        if args.backend=='pss':
            for rel in files:
                site_cfg=args.site/'LBeu2/cfg'/rel
                if site_cfg.is_file() and site_cfg.stat().st_size:
                    files[rel]=site_cfg
        videos=conditions(args.input_dir,files)
        plan=dict(round=ROUND,backend=args.backend,anchor=release['anchor'],mask=5,programs=release['programs'],
                  programs_dir=str(args.programs),config={r:{'path':str(v),'sha256':digest(v)} for r,v in files.items()},
                  inputs=videos,qps=list(QPS),points=56,frames=sum(FRAMES.values())*8)
        freeze(args.out/'run.json',plan)
        if args.backend=='pss':
            station.run(args,plan)
        else:
            local(args,plan)
            if not args.dry_run:
                from ts_r19.full_results import main as summarize
                summarize(['--out',str(args.out)])
