"""Local, frame-complete research runs; no reference software or external scheduler."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import subprocess as sp
import tempfile
import time

ROOT=Path(__file__).resolve().parents[2]
SEQS={
 'BasketballPass':('D','BasketballPass',416,240,50,500),
 'RaceHorses':('D','RaceHorses',416,240,30,300),
 'BQSquare':('D','BQSquare',416,240,60,600),
 'BlowingBubbles':('D','BlowingBubbles',416,240,50,500),
 'BQMall':('C','BQMall',832,480,60,600),
 'PartyScene':('C','PartyScene',832,480,50,500),
 'BasketballDrill':('C','BasketballDrill',832,480,50,500),
 'RaceHorsesC':('C','RaceHorses',832,480,30,300),
 'Johnny':('E','Johnny',1280,720,60,600),
 'FourPeople':('E','FourPeople',1280,720,60,600),
 'KristenAndSara':('E','KristenAndSara',1280,720,60,600),
}
QPS=(22,27,32,37)


def digest(p,count=None):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while count is None or count:
            block=f.read((1<<20) if count is None else min(count,1<<20))
            if not block:
                if count:
                    raise ValueError('short source')
                break
            h.update(block)
            if count is not None:
                count-=len(block)
    return h.hexdigest()


def checked(cmd,log):
    start=time.monotonic()
    result=sp.run(list(map(str,cmd)),capture_output=True,text=True,check=False)
    elapsed=time.monotonic()-start
    log.write_text(json.dumps(list(map(str,cmd)))+'\n'+result.stdout+result.stderr,encoding='utf-8')
    if result.returncode:
        raise RuntimeError(str(log))
    return json.loads(result.stdout),elapsed


def task(t):
    dest,exe,src,manifest=t
    dest.mkdir(parents=True,exist_ok=True)
    sha,method,w,h,fps,n,q=(manifest[k] for k in ('binary','profile','width','height','fps','frames','qp'))
    done=dest/'result.json'
    stream=dest/'full.e3'
    if done.exists():
        old=json.loads(done.read_text(encoding='utf-8'))
        if old['identity']!=manifest or old['stream']!=digest(stream):
            raise ValueError(f'changed run: {dest}')
        return old
    with tempfile.TemporaryDirectory(dir=dest) as temp:
        tmp=Path(temp)
        enc_rec=tmp/'enc.yuv'
        dec_rec=tmp/'dec.yuv'
        bit=tmp/'stream.e3'
        enc,ew=checked([exe,'encode',method,w,h,fps,n,q,src,bit,enc_rec],dest/'encode.log')
        rec_hash=digest(enc_rec)
        if enc_rec.stat().st_size!=w*h*3*n//2 or enc['bytes']!=bit.stat().st_size:
            raise ValueError('invalid encoder length')
        enc_rec.unlink()
        dec,dw=checked([exe,'decode','-b',bit,dec_rec],dest/'decode.log')
        if rec_hash!=digest(dec_rec) or dec_rec.stat().st_size!=w*h*3*n//2:
            raise ValueError('reconstruction mismatch')
        if enc['method']!=method or any(enc[k]!=dec[k] for k in ('method','frames','bytes','qp','fractional_bits')):
            raise ValueError('entropy state mismatch')
        if enc['frames']!=n or enc['qp']!=q or digest(exe)!=sha:
            raise ValueError('identity mismatch')
        row=dict(identity=manifest,encoder=enc,decoder=dec,stream=digest(bit),reconstruction=rec_hash,
                 encode_wall=ew,decode_wall=dw,verified=True)
        bit.replace(stream)
        proof=tmp/'verified.json'
        proof.write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        proof.replace(done)
    return row


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe',required=True,type=Path)
    parser.add_argument('--out',required=True,type=Path)
    parser.add_argument('--videos',type=Path,default=Path.home()/'videos')
    parser.add_argument('--seq',nargs='+',required=True,choices=list(SEQS))
    parser.add_argument('--profiles',nargs='+',required=True)
    parser.add_argument('--jobs',type=int,default=1)
    parser.add_argument('--frames',type=int,default=0)
    parser.add_argument('--qps',type=int,nargs='+',choices=QPS,default=QPS)
    args=parser.parse_args()
    exe=args.exe.resolve()
    binary=digest(exe)
    jobs=[]
    for seq in args.seq:
        cls,name,w,h,fps,n=SEQS[seq]
        if args.frames:
            if not 0<args.frames<=n: raise ValueError('requested frames')
            n=args.frames
        src=args.videos/('class'+cls)/f'{name}_{w}x{h}_{fps}.yuv'
        source=digest(src,w*h*3*n//2)
        for k,q in enumerate(args.qps):
            modes=args.profiles[k%len(args.profiles):]+args.profiles[:k%len(args.profiles)]
            for m in modes:
                meta=dict(sequence=seq,category=cls,width=w,height=h,fps=fps,frames=n,qp=q,
                          profile=m,binary=binary,input_sha256=source)
                jobs.append((args.out/seq/f'Q{q}'/m,exe,src,meta))
    if len({str(job[0]) for job in jobs})!=len(jobs): raise ValueError('duplicate point')
    print(f'points={len(jobs)} jobs={args.jobs} executable={binary}',flush=True)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures=[pool.submit(task,t) for t in jobs]
        for f in as_completed(futures):
            row=f.result()
            info,enc=row['identity'],row['encoder']
            print(info['sequence'],info['profile'],info['qp'],info['frames'],enc['bytes'],
                  round(enc['psnr_y_db'],4),enc['cpu'],row['decoder']['cpu'],flush=True)


if __name__=='__main__':
    main()
