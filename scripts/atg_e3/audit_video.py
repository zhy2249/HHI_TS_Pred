"""Independent per-frame pixel and PSNR verification of the frozen primary comparison."""
import argparse
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from timing import metrics,exe,check
from run import QPS,SEQS,Path,digest


def assess(x):
    src,reader,video,seq,q,m=x
    point=src/'main'/seq/f'Q{q}'/m
    stats=json.loads((point/'result.json').read_text(encoding='utf-8'))
    base=src/'pixel_check'/seq/f'Q{q}'/m
    base.mkdir(parents=True,exist_ok=True)
    dest=base/'result.json'
    enc=stats['encoder']
    if dest.is_file():
        r=json.loads(dest.read_text(encoding='utf-8'))
        check(r['stream']==digest(point/'full.e3') and r['reader']==digest(reader) and
              r['pixels']==stats['reconstruction'],'stale pixel evidence')
        return r
    with TemporaryDirectory(dir=base) as w:
        d=Path(w);rec=d/'y.yuv'
        got=exe([reader,'decode','-b',point/'full.e3',rec])
        sha=digest(rec)
        check(sha==stats['reconstruction'] and got['fractional_bits']==enc['fractional_bits'],'reconstruction mismatch')
        records=metrics(rec,seq,video)
        for ch,(sse,psnr,empty) in zip('yuv',records):
            check(enc['sse_'+ch]==sse and abs(enc['psnr_'+ch+'_db']-psnr)<1e-9,'pixel metrics')
        r=dict(sequence=seq,qp=q,profile=m,frames=got['frames'],reader=digest(reader),stream=digest(point/'full.e3'),
               pixels=sha,max_psnr_gap=max(abs(z[1]-enc['psnr_'+c+'_db']) for c,z in zip('yuv',records)),
               zero_planes=int(sum(z[2] for z in records)),status='matched')
        (d/'ok.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
        (d/'ok.json').replace(dest)
    return r


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runs',type=Path,required=True)
    p.add_argument('--videos',type=Path,default=Path.home()/'videos')
    p.add_argument('--reader',type=Path,required=True)
    p.add_argument('--jobs',type=int,default=1)
    args=p.parse_args()
    jobs=[(args.runs,args.reader,args.videos,s,q,m) for s in list(SEQS)[:8] for q in QPS for m in ('apair','fluma')]
    rows=[]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for row in pool.map(assess,jobs):
            rows.append(row)
            print(row['sequence'],row['qp'],row['profile'],row['max_psnr_gap'],flush=True)
    with (args.runs/'pixels.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
