"""Prepare full-frame jobs with the site's own PSS template and Simulator."""
import os
import getpass
from pathlib import Path
import re
import shlex
import shutil
import subprocess
from tempfile import TemporaryDirectory
import time

from ts_r19.full import BASE, FRAMES, POINTS, ROOT, ROLES, digest, environment, freeze, write_json
import json

SECTION=re.compile(r'^\s*(#\s*)?\[(\w+)\]\s*(?:#.*)?$')
ASSIGN=re.compile(r'^(\s*\w+\s*=\s*)(?:"([^"]*)"|\[([^\]]*)\]|([^#]*?))(\s*(?:#.*)?)$')
GLOBALS={'Main','Cmds','Global','Update'}
TEMPLATE_FILES=('Simulator','pss_clear.sh','pss_reset.sh','xbench.cfg','Update2.txt',
                'LBeu2/ConfigLB.ini','blankChart/AJ2017_2.csv')


def path_token(path):
    value=str(path.resolve())
    if not re.fullmatch(r'[\w./+\-]+',value):
        raise ValueError(f'PSS requires an unquoted path: {value}')
    return value


def field(match):
    return next(x.strip() for x in match.group(2,3,4) if x is not None)


def parts(text):
    section=None
    for line in text.splitlines():
        h=SECTION.match(line)
        if h and not h[1]:
            section=h[2]
        m=ASSIGN.match(line)
        yield line,section,m


def source_directory(site):
    for line,section,m in parts((site/'Update2.txt').read_text(encoding='utf-8-sig')):
        if section=='Main' and m and m[1].split('=')[0].strip()=='sourcedir':
            return Path(field(m))
    raise ValueError('missing sourcedir in the native station template')


def edit(text,changes):
    out=[]
    for line,section,m in parts(text):
        k=(section,m[1].split('=')[0].strip()) if m else None
        if k in changes:
            # PSS accepts a quoted value in both the per-lane INI and Update2.
            line=f'{m[1]}"{changes[k]}"{m[5]}'
        out.append(line)
    return '\n'.join(out)+'\n'


def sequence_table(text):
    header=[]
    memory={}
    section=None
    sequences_started=False
    for line in text.splitlines():
        h=SECTION.match(line)
        if h:
            section=h[2]
            if section not in GLOBALS:
                sequences_started=True
        if not sequences_started:
            header.append(line)
        elif section in FRAMES:
            m=ASSIGN.match(line.strip().removeprefix('#').lstrip())
            if m and m[1].split('=')[0].strip()=='mem':
                memory[section]=int(field(m))
            if m and m[1].split('=')[0].strip()=='cfg' and field(m)!=f'-c cfg/{BASE}':
                raise ValueError(f'incompatible CE encoder configuration for {section}')
    if set(memory)!=set(FRAMES) or min(memory.values())<=0:
        raise ValueError('native CE resource settings are incomplete')
    tail=''.join(f'\n[{s}]\ncfg="-c cfg/{BASE}"\nframecount={n}\nmem={memory[s]}\n' for s,n in FRAMES.items())
    return '\n'.join(header)+'\n',tail


def effective_jobs(run,lane,role,plan):
    result={}
    jobs={}
    key=None
    for line in (run/lane/'jobs.txt').read_text(encoding='utf-8').splitlines():
        if line.strip().startswith('['):
            match=re.fullmatch(r'\[(\w+)_00000\]',line.strip())
            if not match or match[1] in jobs:
                raise ValueError('unknown or repeated native job')
            key=match[1]
            jobs[key]={}
        m=ASSIGN.match(line)
        if key and m:
            name=m[1].split('=')[0].strip()
            if name in jobs[key]:raise ValueError('repeated job setting')
            jobs[key][name]=field(m)
    if set(jobs)!=POINTS:
        raise ValueError(f'{role}: 28 full-length jobs required')
    programs=Path(plan['programs_dir'])/role
    tag='R19J'+role
    for key,job in jobs.items():
        seq,qp=key.rsplit('_Q',1);stem=f'{seq}_{qp}'
        src=plan['inputs'][seq]
        enc=shlex.split(job['Enccmd'])
        wanted=[str(programs/'EncoderApp'),'-c',f'cfg/{BASE}','-c',f'cfg/per-sequence/{seq}.cfg',
                '-i',str(run/'inputs'/Path(src['file']).name),'-f',str(FRAMES[seq]),'-q',qp,'-b',stem+'.bin',
                '-o','/dev/null','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','>',stem+'.log']
        dec=[str(programs/'DecoderApp'),'-b',stem+'.bin','-dph','1','>>',stem+'.log']
        # PSS can omit -f when it equals the sequence CFG's full length.
        # Resolve that command through the exact CFG copied to this job.
        if '-f' not in enc:
            from batch_test import _read_frames_from_cfg
            if _read_frames_from_cfg(run/lane/'cfg/per-sequence'/f'{seq}.cfg')!=FRAMES[seq]:
                raise ValueError(f'{role}/{key}: implicit frame count differs')
            pos=wanted.index('-f')
            del wanted[pos:pos+2]
        if enc!=wanted or shlex.split(job['Deccmd'])!=dec:
            raise ValueError(f'{role}/{key}: generated command differs from frozen test\n{enc}\n{job["Deccmd"]}')
        file=run/'slurm_script'/f'xbench.cfg.{tag}.{key}.sh'
        shell=file.read_text(encoding='utf-8')
        matches=re.findall(r'^#SBATCH\s+--job-name=(\S+)\s*$',shell,re.M)
        calls=[shlex.split(l.strip(),comments=True) for l in shell.splitlines() if l.strip().startswith('srun ')]
        if (len(matches)!=1 or not matches[0].startswith(f'{tag}.{key}[') or len(calls)!=1 or
                f'--chdir={lane}' not in calls[0] or calls[0][-3:]!=[str(run/'Simulator'),'-p','$TASK_PARAM']):
            raise ValueError(f'unknown site scheduler layout: {file}')
        result[key]={'file':str(file.relative_to(run)),'name':matches[0],'sha256':digest(file)}
    if len(list((run/'slurm_script').glob('*.sh')))!=28:
        raise ValueError('unexpected extra scheduler jobs')
    return result


def prepare(args,role,plan):
    run=args.out/role
    lane='LBeu1' if role=='Current' else 'LBeu2'
    marker=run/'native.json'
    callback=ROOT/'scripts/summarize_ts_r19_full.py'
    spec={'role':role,'lane':lane,'run':digest(args.out/'run.json'),
          'callback_sha256':digest(callback),'summary_sha256':digest(ROOT/'scripts/ts_r19/full_results.py'),
          'template':{k:digest(args.site/k) for k in TEMPLATE_FILES}}
    if marker.is_file():
        result=json.loads(marker.read_text(encoding='utf-8'))
        if result['identity']!=spec or any(digest(run/k)!=h for k,h in result['files'].items()):
            raise ValueError(f'changed native run or template: {run}')
        if effective_jobs(run,lane,role,plan)!=result['jobs']:
            raise ValueError(f'changed queued jobs: {run}')
        return run,result
    if run.exists():
        owner=run/'.r19-preparing.json'
        if not owner.is_file() or json.loads(owner.read_text(encoding='utf-8'))!=spec or (run/'receipts.json').exists():
            raise ValueError(f'unregistered existing directory: {run}')
        run.rename(run.with_name(f'{role}-incomplete-{time.time_ns()}'))
    run.mkdir()
    freeze(run/'.r19-preparing.json',spec)
    for name in ('Simulator','pss_reset.sh','pss_clear.sh'):
        shutil.copy2(args.site/name,run/name)
    (run/'Simulator').chmod(0o755)
    (run/'inputs').mkdir()
    for source in plan['inputs'].values():
        f=Path(source['file'])
        (run/'inputs'/f.name).symlink_to(f)
    common_dir=run/lane/'cfg'
    for name,meta in plan['config'].items():
        target=common_dir/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(meta['path'],target)
    programs=args.programs/role
    command=(f'{path_token(programs/"EncoderApp")} (cfg) -c cfg/per-sequence/(name).cfg -i (file) '
             '(skip) (frames) (ip) -q (qp) (qpif) -b (name)_(qp)(seg).bin -o /dev/null '
             '--PrintHexPSNR=1 --SEIDecodedPictureHash=1 > (name)_(qp)(seg).log')
    changes={('Main','sourcedir'):path_token(run/'inputs')+'/',('Main','ctc2017'):'../AJ2017_2.csv',
             ('Main','spaceEfficiency'):'0',('Main','enableMemUpdate'):'false',
             ('Main','encoderRuns'):'1',('Main','decoderRuns'):'10',('Main','enableFrameRdOutput'):'false',
             ('Main','enableParcatDecOutput'):'false',('Global','qps'):'22 27 32 37',
             ('Global','QPIncrementFrame'):'-1 -1 -1 -1',('Cmds','encoder'):command,
             ('Cmds','decoder'):f'{path_token(programs/"DecoderApp")} -b (name)_(qp)(seg).bin -dph 1 >> (name)_(qp)(seg).log',
             ('Cmds','parcat'):path_token(programs/'parcat')}
    ini,seqs=sequence_table((args.site/'LBeu2/ConfigLB.ini').read_text(encoding='utf-8-sig'))
    (run/lane/'ConfigLB.ini').write_text(edit(ini,{**changes,('Update','Update'):'../Update2.txt'})+seqs,encoding='utf-8')
    override=(args.site/'Update2.txt').read_text(encoding='utf-8-sig')
    if any(section not in GLOBALS for _,section,m in parts(override) if m):
        raise ValueError('unexpected site-specific sequence overrides')
    (run/'Update2.txt').write_text(edit(override,changes),encoding='utf-8')
    template=(args.site/'xbench.cfg').read_text(encoding='utf-8-sig')
    bench,n=re.subn(r'(?ms)^\[BenchList\][^\n]*\n.*?(?=^\[\w+\])',f'[BenchList]\nR19J{role}=[{lane}]\n\n',template,count=1)
    if n!=1:raise ValueError('missing station BenchList')
    (run/'xbench.cfg').write_text(bench,encoding='utf-8')
    shutil.copyfile(args.site/'blankChart/AJ2017_2.csv',run/'AJ2017_2.csv')
    with (run/'prepare.txt').open('wb') as log, TemporaryDirectory(dir=run) as fake:
        for name,code in [('sbatch',0),('squeue',0),('srun',91),('scancel',92)]:
            f=Path(fake)/name
            f.write_text(f'#!/bin/sh\nexit {code}\n',encoding='utf-8');f.chmod(0o755)
        env=environment(role);env['PATH']=fake+os.pathsep+env['PATH']
        for cmd in (['bash','./pss_reset.sh'],['./Simulator','-c','xbench.cfg']):
            subprocess.run(cmd,cwd=run,env=env,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,check=True,timeout=180)
    for name in ('slurm_out','slurm_err'):(run/name).mkdir(exist_ok=True)
    jobs=effective_jobs(run,lane,role,plan)
    for item in jobs.values():
        script=run/item['file']
        lines=script.read_text(encoding='utf-8').splitlines()
        after=next(i for i,line in enumerate(lines) if line.strip().startswith('srun '))+1
        lines[after:after]=['r19_status=$?', '[ "$r19_status" -eq 0 ] || exit "$r19_status"',
                            f'python3 {path_token(callback)} --out {path_token(args.out)} --if-complete || exit $?']
        script.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    jobs=effective_jobs(run,lane,role,plan)
    files=['Simulator','Update2.txt','xbench.cfg',f'{lane}/ConfigLB.ini',
           *[f'{lane}/cfg/{name}' for name in plan['config']]]
    result=dict(identity=spec,jobs=jobs,files={k:digest(run/k) for k in files})
    write_json(marker,result)
    return run,result


def retry_terminal(run,plan,records,env):
    from ts_r19.full_results import chart_rows
    chart=chart_rows(run/'AJ2017_2.csv')
    accepted={}
    for point,record in records.items():
        seq,q=point.rsplit('_Q',1)
        row=chart.get(f'{seq}.Q{q}.ecm.lb',[])
        if record.get('state')=='accepted' and not (len(row)>9 and row[9].strip().lower()=='pass'):
            accepted[str(record['id'])]=point
    if not accepted:return
    ids=','.join(accepted)
    # The native simulator owns one jobs.txt per lane. Edit statuses only
    # after all jobs from that lane have left the queue.
    all_ids={str(r['id']) for r in records.values() if r.get('state')=='accepted'}
    queue=subprocess.check_output(['squeue','-h','-u',getpass.getuser(),'-o','%A'],env=env,text=True)
    if all_ids.intersection(line.strip().split('_',1)[0] for line in queue.splitlines()):
        print('waiting for the native lane to finish before resetting failed points',run)
        return
    reply=subprocess.check_output(['sacct','-n','-X','-P','-j',ids,'-o','JobIDRaw,State'],env=env,text=True)
    terminal={'COMPLETED','FAILED','CANCELLED','TIMEOUT','OUT_OF_MEMORY','NODE_FAIL','PREEMPTED','BOOT_FAIL','DEADLINE'}
    lane=run/plan['identity']['lane']
    states={}
    for line in reply.splitlines():
        fields=line.rstrip('|').split('|')
        if len(fields)==2 and fields[1].strip() and re.fullmatch(r'\d+(?:_\d+)?',fields[0]):
            states.setdefault(fields[0].split('_',1)[0],set()).add(fields[1].split()[0].rstrip('+'))
    for job_id,final in states.items():
        if job_id not in accepted or not final<=terminal:continue
        point=accepted[job_id]
        archive=run/'history'/point/job_id
        archive.mkdir(exist_ok=True,parents=True)
        write_json(archive/'prior.json',records[point])
        seq,qp=point.rsplit('_Q',1)
        for suffix in ('.log','.bin'):
            f=lane/(seq+'_'+qp+suffix)
            if f.exists() and not (archive/f.name).exists():f.rename(archive/f.name)
        jobs=lane/'jobs.txt'
        content=jobs.read_text(encoding='utf-8')
        pattern=rf'(?m)(^\[{re.escape(point)}_00000\]\s*\n\s*Status\s*=\s*)\d+'
        content,n=re.subn(pattern,lambda m:m[1]+'0',content)
        if n!=1:raise ValueError(f'{point}: cannot reset native status')
        temp=jobs.with_suffix('.retry.tmp');temp.write_text(content,encoding='utf-8');temp.replace(jobs)
        records[point]={'state':'retry','previous':job_id}
        write_json(run/'receipts.json',records)


def send(run,plan,role,retry_failed=False):
    receipt=run/'receipts.json'
    records=json.loads(receipt.read_text(encoding='utf-8')) if receipt.exists() else {}
    env=environment(role)
    if retry_failed:retry_terminal(run,plan,records,env)
    for key,job in plan['jobs'].items():
        if key in records and records[key].get('state')=='accepted':
            continue
        if key in records and records[key].get('state')=='submitting':
            rows=subprocess.check_output(['squeue','-h','--name',job['name'],'-o','%A|%j'],cwd=run,env=env,text=True)
            matches={s.split('|',1)[0].split('_',1)[0] for s in rows.splitlines()
                     if '|' in s and s.split('|',1)[1]==job['name']}
            if not matches and records[key].get('started'):
                history=subprocess.check_output(['sacct','-n','-X','-P','--name',job['name'],
                                                 '--starttime',records[key]['started'],'-o','JobID,JobName%400'],
                                                cwd=run,env=env,text=True)
                for line in history.splitlines():
                    parts=line.rstrip('|').split('|')
                    if len(parts)==2 and parts[1]==job['name'] and re.fullmatch(r'\d+(?:_\d+)?',parts[0]):
                        matches.add(parts[0].split('_',1)[0])
            if len(matches)!=1 or not next(iter(matches)).isdigit():
                raise ValueError(f'{key}: ambiguous earlier submission; inspect squeue/sacct and {receipt}')
            records[key]={'state':'accepted','id':matches.pop(),'job':job['name'],'recovered':True}
            write_json(receipt,records)
            continue
        records[key]={'state':'submitting','job':job['name'],'started':time.strftime('%Y-%m-%dT%H:%M:%S')}
        write_json(receipt,records)
        reply=subprocess.run(['sbatch','--parsable',job['file']],cwd=run,env=env,text=True,capture_output=True)
        if reply.returncode:
            records[key].update(state='rejected',error=reply.stderr.strip())
            write_json(receipt,records)
            raise ValueError(reply.stderr)
        number=reply.stdout.strip().split(';')[0]
        if not number.isdigit():raise ValueError(f'ambiguous sbatch receipt: {reply.stdout}')
        records[key].update(state='accepted',id=number)
        write_json(receipt,records)


def run(args,plan):
    for role in ROLES:
        work,prepared=prepare(args,role,plan)
        if not args.dry_run:
            send(work,prepared,role,args.retry_failed)
        print(role,'native jobs',len(prepared['jobs']),work)
