"""Read-only Current stream captures for paired cost experiments."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import os

# Read a previously frozen config and its absolute run paths if a capture moved between worktrees.
ROOT=Path(os.environ.get('E4_CAPTURE_ROOT',Path(__file__).resolve().parents[2])).resolve()
DEFAULT=Path(os.environ.get('E4_INBOX',ROOT.parent/'HHI_TS_R82_fast/runs/decoder_speed/control')).resolve()
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def capture(program,source,dest,frames):
    dest.mkdir(exist_ok=True,parents=True)
    marker=dest/'identity.json'
    info=dict(reader=sha(program),stream=sha(source),frames=frames)
    if marker.exists() and info==json.loads(marker.read_text(encoding='utf-8')):
        if all((dest/f'{i}.ev').is_file() for i in range(frames)):return
    env={k:v for k,v in os.environ.items() if not k.startswith(('GEOM_','TS_'))}
    env.update(GEOM_MODE='capture',GEOM_DIR=str(dest))
    with (dest/'decode.log').open('w',encoding='utf-8') as f:
        subprocess.run([program,'-b',source],check=True,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
    body=(dest/'decode.log').read_text(encoding='utf-8')
    if body.count('(OK)')!=frames or 'TS_FIXED_PREDICTOR=current' not in body:
        raise RuntimeError(str(source))
    for i in range(frames):
        if not (dest/f'{i}.ev').stat().st_size%8==0:raise ValueError('invalid trace')
    marker.write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--reader',type=Path,default=ROOT/'runs/atg_e4_20261214/DecoderTrace')
    p.add_argument('--inbox',type=Path,default=DEFAULT)
    a=p.parse_args()
    meta=json.loads((a.inbox/'identity.json').read_text(encoding='utf-8'))
    for name,row in sorted(meta['streams'].items()):
        if name.startswith(('BasketballPass','BQSquare')):continue
        directory=a.inbox/name
        source=directory/'Current.bin'
        if row['files']['Current.bin']!=sha(source) or row['files']['original.log']!=sha(directory/'original.log'):
            raise ValueError(name)
        capture(a.reader.resolve(),source.resolve(),(a.out/name).resolve(),row['frames'])
        print(name,row['frames'],source.stat().st_size,flush=True)
if __name__=='__main__':main()
