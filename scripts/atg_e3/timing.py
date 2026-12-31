"""Paired CPU check, independent uncompressed YUV metrics and full stream equality."""
from pathlib import Path
import tempfile
import os
import argparse
import numpy as np
import subprocess
import json
import csv
from run import SEQS,digest

def check(condition,why):
    if not condition: raise ValueError(why)

def metrics(path,sequence,video):
    cls,name,w,h,fps,n=SEQS[sequence]
    sz=w*h
    src=video/('class'+cls)/f'{name}_{w}x{h}_{fps}.yuv'
    count=n*sz*3//2
    original=np.memmap(src,dtype=np.uint8,mode='r',shape=(n,sz*3//2))
    rec=np.memmap(path,dtype=np.uint8,mode='r',shape=original.shape)
    ps=[]
    for first,size in [(0,sz),(sz,sz//4),(sz*5//4,sz//4)]:
        errs=[]
        for b in range(0,n,50):
            sl=(slice(b,b+50),slice(first,first+size))
            arr=original[sl].astype('int32')-rec[sl]
            errs.extend(np.sum(arr*arr,axis=1,dtype=np.int64))
        ps.append((sum(errs),np.mean(10*np.log10(65025.*size/np.maximum(errs,1))),sum(v==0 for v in errs)))
    return ps

def exe(cmd):
    p=subprocess.run(list(map(str,cmd)),check=False,capture_output=True,text=True)
    if p.returncode:raise RuntimeError(p.stderr)
    return json.loads(p.stdout)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runs',type=Path,required=True)
    p.add_argument('--videos',type=Path,default=Path.home()/'videos')
    p.add_argument('--seq',choices=SEQS,default='RaceHorses')
    p.add_argument('--qp',type=int,default=32)
    p.add_argument('--cpu',type=int,default=0)
    p.add_argument('--repeat',action='store_true',help='fresh timing group after batch jobs finish')
    args=p.parse_args()
    os.sched_setaffinity(0,{args.cpu})
    r=args.runs
    seq=args.seq
    q=args.qp
    cls,name,w,h,fps,n=SEQS[seq]
    src=args.videos/('class'+cls)/f'{name}_{w}x{h}_{fps}.yuv'
    methods=('apair','fluma','aluma','fpair')
    jobs=[(m,prog) for m in methods for prog in ('v3','fast/fast')]
    out=r/(f'timing_{seq}_{q}'+('_repeat' if args.repeat else ''))
    out.mkdir(exist_ok=True)
    rows=[]
    for order in [jobs,jobs[::-1]]:
        for m,prog in order:
            ref=json.loads((r/'main'/seq/f'Q{q}'/m/'result.json').read_text(encoding='utf-8'))
            file=out/(m+'_'+prog.split('/')[-1]+'_'+str(int(order!=jobs))+'.json')
            if file.is_file():
                row=json.loads(file.read_text(encoding='utf-8'))
                check(row['binary']==digest(r/prog) and row['stream']==ref['stream'],'cached evidence mismatch')
            else:
                with tempfile.TemporaryDirectory(dir=out) as name0:
                    d=Path(name0)
                    bit=d/'coded.e3'
                    rec=d/'rec.yuv'
                    enc=exe([r/prog,'encode',m,w,h,fps,n,q,src,bit,rec])
                    check(digest(bit)==ref['stream'] and digest(rec)==ref['reconstruction'],'re-encode')
                    rec.unlink()
                    dec=exe([r/prog,'decode','-b',bit,rec])
                    check(digest(rec)==ref['reconstruction'],'decode')
                    ps=metrics(rec,seq,args.videos)
                    for comp,(sse,value,zeros) in zip('yuv',ps):
                        check(sse==enc['sse_'+comp] and abs(value-enc[f'psnr_{comp}_db'])<1e-9,'PSNR')
                    row=dict(sequence=seq,qp=q,frames=n,method=m,variant=prog,pass_id=int(order!=jobs),
                             cpu=args.cpu,binary=digest(r/prog),stream=ref['stream'],reconstruction=ref['reconstruction'],
                             enc_s=enc['cpu'],dec_s=dec['cpu'],max_psnr_error=max(abs(ps[i][1]-enc[f'psnr_{c}_db']) for i,c in enumerate('yuv')),
                             zero_planes=int(sum(v[2] for v in ps)))
                file.write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
            rows.append(row)
            print(m,prog,row['enc_s'],row['dec_s'],flush=True)
    with (out/'times.csv').open('w',encoding='utf-8',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        wr.writeheader();wr.writerows(rows)

if __name__=='__main__':main()
