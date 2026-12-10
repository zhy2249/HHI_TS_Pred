"""Re-encode a matched 32-picture Current window while discarding all experimental trial outputs."""
import argparse
import filecmp
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess

from j_build import PROBE,SOURCE
from window_results import RAW,ROOT,WINDOWS,actual,sha
from results import pictures,picture_rd,seconds

CASES=tuple((seq,skip,q) for q in (32,27,22,37) for skip in (96,352) for seq in ('BasketballPass','BQSquare'))
HOLDOUT=WINDOWS.parent.parent/'r18_lattice/holdout.json'
FORWARD=tuple((seq,start,q) for q in (32,27) for seq,start in (('RaceHorses',160),('BlowingBubbles',256)))
ALL_CASES=CASES+FORWARD
BANNER='TS R17 owner-J=v1; commit=current; collect=1,4,7; owners=0..5'
LATTICE_BANNER='TS R18 lattice-J=v1; commit=current; collect=1,2,3; owners=0,4; Y'
WRITER_BANNER='TS R18 selected-Y=v1; source=Current; stats=final-writer'
LINE_BANNER='TS R18 line-J=v1; commit=current; collect=3,4,5'
BANK_BANNER='TS R18 subsets=v1; commit=current; masks=1..7'


def identifier(binary):
    path=binary.parent/'lattice.json'
    if not path.exists():
        return BANNER
    spec=json.loads(path.read_text())
    if spec['banner']!=LATTICE_BANNER or spec['encoder']!=sha(binary) or spec['base']!=SOURCE:
        raise ValueError('lattice observer identity')
    if 'line' in spec:
        return LINE_BANNER
    if 'bank' in spec:
        return BANK_BANNER
    return WRITER_BANNER if 'selected' in spec else LATTICE_BANNER


def paths(folder,case):
    seq,skip,q=case
    return folder/f'{seq}_s{skip}_q{q}'


def reference(case):
    seq,skip,q=case
    spec=json.loads((HOLDOUT if case in FORWARD else WINDOWS).read_text())
    raw=ROOT/spec['raw'] if case in FORWARD else RAW
    w=next(r for r in spec['panels'] if r['sequence']==seq and r['start']==skip)
    r,_=actual(raw,'current',w,q,spec,None,{})
    r['result']=str(raw/r['result'])
    return r,Path(spec['anchor_directory'])/'DecoderApp'


def validate(folder,binary,case):
    r,decoder=reference(case)
    path=paths(folder,case)
    ok=json.loads((path/'ok.json').read_text())
    attempt=path/ok['attempt']
    if (ok['observer']!=sha(binary) or ok['decoder']!=sha(decoder) or
            ok['current_stream']!=r['stream_sha'] or ok['current_receipt']!=r['resume_fingerprint']):
        raise ValueError('cached observer or paired anchor changed')
    for name in ('encode','decode'):
        if sha(attempt/f'{name}.log.gz')!=ok[name+'_log']:
            raise ValueError('stored observation changed')
    with gzip.open(attempt/'encode.log.gz','rt') as f: text=f.read()
    with gzip.open(attempt/'decode.log.gz','rt') as f: decoded=f.read()
    parent=Path(r['result']).with_suffix('.encode.log').read_text()
    if (identifier(binary) not in text or 'TS_FIXED_PREDICTOR=current;' not in text or
            pictures(text,32,False)!=pictures(parent,32,False) or pictures(decoded,32,True)!=pictures(parent,32,False)):
        raise ValueError('incomplete Current-only replay')
    ok.update(observer_cpu_s=seconds(text),readback_cpu_s=seconds(decoded),current_cpu_s=r['enc_cpu_s'])
    return text,ok


def archive(log):
    dst=log.with_suffix('.log.gz')
    with log.open('rb') as src,gzip.open(dst,'xb',compresslevel=7) as target:
        shutil.copyfileobj(src,target)
    with gzip.open(dst,'rb') as check:
        if check.read()!=log.read_bytes():raise ValueError('compressed log mismatch')
    log.unlink()
    return sha(dst)


def capture(folder,binary,case):
    r,decoder=reference(case)
    build=json.loads((binary.parent/'build.json').read_text())
    if build['source']!=SOURCE or build['encoder_sha256']!=sha(binary):
        raise ValueError('unregistered private encoder')
    dest=paths(folder,case)
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/'ok.json').exists():
        validate(folder,binary,case)
        return
    attempt=dest/f"attempt_{1+len(list(dest.glob('attempt_*'))):02d}"
    attempt.mkdir()
    base=Path(r['result'])
    cmd=json.loads(base.with_suffix('.done.json').read_text())['command']
    stream=attempt/'checked.bin'
    cmd[0]=str(binary)
    cmd[cmd.index('-b')+1]=str(stream)
    env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
    env['TS_FIXED_PREDICTOR']='current'
    enc=attempt/'encode.log'
    dec=attempt/'decode.log'
    with enc.open('x') as log:
        subprocess.run(cmd,cwd=ROOT/'scripts/HHI测试cfg/LBeu',env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    native=base.with_suffix('.encode.log')
    text=enc.read_text()
    if (identifier(binary) not in text or 'TS_FIXED_PREDICTOR=current;' not in text or
            not filecmp.cmp(base.with_suffix('.bin'),stream,shallow=False) or sha(stream)!=r['stream_sha'] or
            picture_rd(enc)!=picture_rd(native) or pictures(text,32,False)!=pictures(native.read_text(),32,False)):
        raise ValueError(f'experimental state leaked into the parent: {case}')
    if not all(tag in text for tag in ('@R17JS ','@R17JV ','@R17JW ')):
        raise ValueError('missing paired scores')
    if text.count('@R17JW ')>288:
        raise ValueError('unbounded witness log')
    if LATTICE_BANNER in text and not 0<text.count('@R18T ')<=27:
        raise ValueError('missing or excessive lattice traces')
    if WRITER_BANNER in text and (text.count('@R18P ')!=32 or text.count('@R18Y ')!=12):
        raise ValueError('missing or excessive Writer summary')
    if LINE_BANNER in text and (text.count('@R18D ')!=text.count('@R18T ') or text.count('@R18C ')!=1):
        raise ValueError('incomplete line search samples')
    if BANK_BANNER in text and (text.count('@R18B ')!=14 or not 0<text.count('@R18BW ')<=56):
        raise ValueError('missing or excessive subset summaries')
    with dec.open('x') as log:
        subprocess.run([decoder,'-b',stream,'-dph','1','-o',''],cwd=ROOT,env=env,stdout=log,
                       stderr=subprocess.STDOUT,check=True)
    if pictures(dec.read_text(),32,True)!=pictures(text,32,False):
        raise ValueError('Current decoder hash mismatch')
    info=dict(sequence=case[0],start=case[1],qp=case[2],frames=32,attempt=attempt.name,
              observer=sha(binary),decoder=sha(decoder),current_stream=sha(stream),current_receipt=r['resume_fingerprint'],
              command=cmd,matched_bytes=stream.stat().st_size,encode_log=archive(enc),decode_log=archive(dec))
    # The separate copy is byte-identical. The immutable canonical stream is retained.
    stream.unlink()
    tmp=attempt/'verified.json'
    tmp.write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
    tmp.rename(dest/'ok.json')
    validate(folder,binary,case)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--probe',type=Path,default=PROBE)
    p.add_argument('--folder',type=Path,default=RAW/'j_current')
    p.add_argument('--digest',required=True)
    p.add_argument('--case',type=int,choices=range(len(CASES)),required=True)
    args=p.parse_args()
    capture(args.folder.resolve(),args.probe.resolve()/args.digest/'EncoderApp',CASES[args.case])
