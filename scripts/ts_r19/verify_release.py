"""Verify a frozen encoder on an existing 32-picture Current point. No full-length run."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import filecmp
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts/ts_r17'))
from verify import ENV, LEAN
from j_capture import ALL_CASES, archive, reference
from results import sha, seconds, picture_rd, pictures

DATA=ROOT/'docs/experiments/results'
RAW=ROOT/'runs/ts_amp_r19'


def account(text):
    groups={}
    for line in text.splitlines():
        if line.startswith('@R19J '):
            scope,subtype,*v=line.split()[1:]
            group=int(scope),int(subtype)
            if len(v)!=9 or group in groups or any(i not in (0,1) for i in group):
                raise ValueError('invalid R19 statistics')
            keys=['calls','priced','plans','parent','identity','local','children','base','gain']
            row=Counter(dict(zip(keys,map(Decimal,v))))
            if (min(row.values())<0 or row['priced']>row['calls'] or row['parent']+row['identity']+row['local']+
                    row['children']!=row['calls'] or row['gain']>row['base']):
                raise ValueError('inconsistent offer accounting')
            groups[group]=row
    if len(groups)!=4 or text.count('@R19C 0 0')!=1:
        raise ValueError('incomplete scope or lost final coefficient identity')
    result={}
    for scope,name in enumerate(('eligible','issued')):
        row=Counter()
        for i in (0,1):
            row.update(groups[scope,i])
        if row['priced']!=row['calls'] or row['base']<=0:
            raise ValueError('nonfinite comparison population')
        result[name]={**{k:int(row[k]) for k in list(row) if k not in ('base','gain')},
                      'base_bits':float(row['base']/32768),'gain_bits':float(row['gain']/32768),
                      'delta_pct':float(-100*row['gain']/row['base'])}
    return result


def read(path):
    with path.open() as f:return list(csv.DictReader(f))


def check_native_samples(text,mask):
    result={}
    for tag,checker,limit in (('@R19T ','CheckLattice.lean',18),('@R19W ','CheckOfferSet.lean',16)):
        rows=[s[len(tag):] for s in text.splitlines() if s.startswith(tag)]
        if not 0<len(rows)<=limit:
            raise ValueError('missing or excessive R19 witnesses')
        if tag=='@R19T ' and {int(r.split()[0]) for r in rows}!={n for n in range(1,4) if mask&(1<<(n-1))}:
            raise ValueError('inactive release proposal')
        cmd=['lake','env','lean','--run',checker]
        def replay(records):
            return subprocess.run(cmd,cwd=LEAN,env=ENV,input='\n'.join(records)+'\n',
                                  text=True,capture_output=True,timeout=60)
        success=replay(rows)
        fields=success.stdout.split()
        if success.returncode or fields[:2]!=['PASS',str(len(rows))]:
            raise ValueError(success.stdout+success.stderr)
        v=rows[0].split()
        pos=35 if tag=='@R19T ' else -1
        v[pos]=str(int(v[pos])^1)
        failure=replay([' '.join(v)])
        expected='lattice winner mismatch' if tag=='@R19T ' else 'offer result mismatch'
        if not failure.returncode or expected not in failure.stderr:
            raise ValueError('corrupt release sample was accepted')
        result[checker]=dict(verified=success.stdout.strip(),checker=sha(LEAN/checker),corrupt='rejected')
    return result


def validate_shadow(case,mask,measured):
    seq,start,q=case
    def match(r):
        return (r['sequence'],int(r['start']),int(r['qp']))==case
    bank=DATA/'r18_lattice/bank4/offers/points.csv'
    if bank.is_file():
        matched=[r for r in read(bank) if match(r) and int(r['mask'])==mask]
        for row in matched:
            actual=measured[row['scope']]
            if (int(row['trials'])!=actual['calls'] or
                    any(int(row[k])!=actual[k] for k in ('identity','local','children')) or
                    abs(float(row['gain_bits'])-actual['gain_bits'])>1e-6 or
                    abs(float(row['base_bits'])-actual['base_bits'])>1e-5):
                raise ValueError('release differs from the independent native subset experiment')
        if matched:
            if len(matched)!=2:raise ValueError('incomplete subset comparison')
            return 'exact bank counts, original costs, winners and gains'
    held=DATA/'r18_lattice/holdout4'
    if seq not in ('RaceHorses','BlowingBubbles'):
        raise ValueError('no registered reference for this release check')
    a=next(r for r in read(held/'windows.csv') if match(r) and r['method']=='r18_children' and r['slice_type']=='all')
    b=next(r for r in read(held/'final_writer/points.csv') if match(r) and r['method']=='r18_children')
    for scope,ref,n,base,gain in [('eligible',a,'comparable','best_anchor_bits_sum','gross_gain_bits_sum'),
                                  ('issued',b,'tus','anchor_bits','gain_bits')]:
        actual=measured[scope]
        if (actual['calls']!=int(ref[n]) or abs(float(ref[base])-actual['base_bits'])>1e-5 or
                not mask&4 or actual['gain_bits']+1e-6<float(ref[gain]) or actual['gain_bits']<=0):
            raise ValueError('release lost the prequalified single-candidate opportunity on holdout')
        if mask==4 and abs(float(ref[gain])-actual['gain_bits'])>1e-6:
            raise ValueError('single-method conditional score mismatch')
    return 'identical baseline and at least the full guarded R18-3 gain'


def run(args):
    case=ALL_CASES[args.case]
    reference_point,decoder=reference(case)
    stem=Path(reference_point['result'])
    frozen=args.bin.resolve()/'EncoderApp'
    program=sha(frozen)
    if program!=args.sha:
        raise ValueError('encoder differs from its registered SHA256')
    mask=0 if args.role=='off' else args.mask
    info=dict(role=args.role,case=args.case,sequence=case[0],start=case[1],qp=case[2],frames=32,
              mask=mask,encoder=program,decoder=sha(decoder),anchor=reference_point['stream_sha'])
    if args.trace:info['trace_requested']=True
    folder=args.out.resolve()/f"{args.role}_m{mask}"/f'{case[0]}_s{case[1]}_q{case[2]}'
    folder.mkdir(parents=True,exist_ok=True)
    marker=folder/'ok.json'
    if marker.exists():
        old=json.loads(marker.read_text())
        if any(old[k]!=v for k,v in info.items()):
            raise ValueError('prior receipt belongs to a different comparison')
        path=folder/old['attempt']
        if sha(path/'encode.log.gz')!=old['encode_log'] or sha(path/'decode.log.gz')!=old['decode_log']:
            raise ValueError('modified retained log')
        if args.role in ('apply','timed') and sha(path/'stream.bin')!=old['stream']:
            raise ValueError('changed deployment-check bitstream')
        return old
    attempt=folder/f"attempt_{1+len(list(folder.glob('attempt_*'))):02d}"
    attempt.mkdir()
    output=attempt/'stream.bin'
    cmd=json.loads(stem.with_suffix('.done.json').read_text())['command'].copy()
    cmd[0]=str(frozen)
    cmd[cmd.index('-b')+1]=str(output)
    env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
    env.update(TS_FIXED_PREDICTOR='current',TS_R19_MASK=str(mask),
               TS_R19_SHADOW=str(int(args.role=='shadow')),TS_R19_STATS=str(int(args.role in ('shadow','apply'))))
    if args.trace:env['TS_R19_TRACE']='1'
    encoded=attempt/'encode.log'
    decoded=attempt/'decode.log'
    with encoded.open('x') as log:
        subprocess.run(cmd,cwd=ROOT/'scripts/HHI测试cfg/LBeu',env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    text=encoded.read_text()
    actual='off' if not mask else ('shadow' if args.role=='shadow' else 'apply')
    if (f'role={actual} stats={env["TS_R19_STATS"]} syntax=current' not in text or
            f'TS R19 version=owner-lattice-v1 mask={mask} ' not in text):
        raise ValueError('wrong active encoder configuration')
    original=stem.with_suffix('.encode.log')
    equal=filecmp.cmp(output,stem.with_suffix('.bin'),shallow=False)
    if args.role in ('shadow','off') and (not equal or picture_rd(encoded)!=picture_rd(original)):
        raise ValueError('R19 observation perturbed the original trajectory')
    with decoded.open('x') as log:
        subprocess.run([decoder,'-b',output,'-dph','1','-o',''],cwd=ROOT,env={**env,'TS_FIXED_PREDICTOR':'current'},
                       check=True,stdout=log,stderr=subprocess.STDOUT)
    digest=pictures(text,32,False)
    if pictures(decoded.read_text(),32,True)!=digest:
        raise ValueError('unmodified Current decoder did not reproduce the encoder')
    metrics=account(text) if args.role in ('shadow','apply') else {}
    agreement=validate_shadow(case,mask,metrics) if args.role=='shadow' else ''
    if args.trace:info['lean']=check_native_samples(text,mask)
    info.update(agreement=agreement,stats=metrics,stream=sha(output),matched_bytes=equal,
                bytes=output.stat().st_size,encoder_cpu_s=seconds(text),decoder_cpu_s=seconds(decoded.read_text()),
                paired_anchor_cpu_s=reference_point['enc_cpu_s'],attempt=attempt.name,command=cmd,
                encode_log=archive(encoded),decode_log=archive(decoded))
    if equal and args.role in ('shadow','off'):
        output.unlink()
    tmp=attempt/'receipt.json'
    tmp.write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
    tmp.rename(marker)
    return info


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin',type=Path,required=True)
    parser.add_argument('--sha',required=True)
    parser.add_argument('--mask',type=int,choices=range(1,8),required=True)
    parser.add_argument('--role',choices=('off','shadow','apply','timed'),required=True)
    parser.add_argument('--case',type=int,choices=range(len(ALL_CASES)),required=True)
    parser.add_argument('--out',type=Path,default=RAW/'validation')
    parser.add_argument('--trace',action='store_true')
    args=parser.parse_args()
    if args.trace and args.role!='shadow':
        parser.error('level traces apply only to the shadow check')
    result=run(args)
    print(result['sequence'],result['qp'],result['role'],result['matched_bytes'],result['stats'],flush=True)
