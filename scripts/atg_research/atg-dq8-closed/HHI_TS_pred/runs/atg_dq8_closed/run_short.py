#!/usr/bin/env python3
"""Optional single-point rerun. No scheduler, automatic batch, or parameter search.

Example:
  python3 run_short.py --anchor Current --candidate HHI --video /samples/Johnny_1280x720_60.yuv \
      --config LB --name Johnny --qp 27 --out results --core 2
Uses the original decoder to check both reconstructed pictures.
"""
from argparse import ArgumentParser
import csv, hashlib, json, os, re, resource, statistics, struct, subprocess, time
from pathlib import Path

root=Path(__file__).resolve().parent
def hash_bytes(blob):return hashlib.sha256(blob).hexdigest()
def fingerprint(f):return hash_bytes(f.read_bytes())
def double(s):return struct.unpack('>d',bytes.fromhex(s))[0]
def inputs():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--anchor',type=Path,required=True)
    p.add_argument('--candidate',type=Path,required=True)
    p.add_argument('--video',type=Path,required=True)
    p.add_argument('--config',choices=['LB','RA'],required=True)
    p.add_argument('--name',choices=['BasketballDrill','Johnny'],required=True)
    p.add_argument('--qp',type=int,choices=[22,27,32,37],required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--core',type=int,required=True)
    return p.parse_args()
def main():
    args=inputs()
    n=32 if args.config=='LB'else 33
    case='%s_%s_s64_f%d_q%d'%(args.config,args.name,n,args.qp)
    cfg=args.candidate.resolve()/'cfg'
    cfg0=cfg/('encoder_lowdelay_nx2High.cfg'if args.config=='LB'else'encoder_randomaccess_nx2High.cfg')
    seq=cfg/'per-sequence'/(args.name+'.cfg')
    video=args.video.resolve()
    expected=[x for x in csv.DictReader((root/'tables/inputs.csv').read_text().splitlines()) if x['case']==case]
    assert len(expected)==2
    a=args.anchor.resolve()/'bin/release'
    b=args.candidate.resolve()/'bin/release'
    w,h=(832,480)if args.name=='BasketballDrill'else(1280,720)
    frame=w*h*3//2
    with video.open('rb')as f:
        f.seek(frame*64);raw=hash_bytes(f.read(n*frame))
    for x in expected:
        if (raw,fingerprint(cfg0),fingerprint(seq))!=(x['raw'],x['cfg'],x['cfgseq']):
            raise ValueError('Input or configuration hash differs from the original')
    os.sched_setaffinity(0,{args.core})
    out=args.out.resolve()/case
    out.mkdir(exist_ok=False,parents=True)
    rows=[]
    for side,exe in (('Current',a),('DQ8',b)):
        dest=out/side;dest.mkdir()
        arg=[str(exe/'EncoderApp'),'-c',str(cfg0),'-c',str(seq),'-i',str(video),'-fs','64','-f',str(n),'-q',str(args.qp),
            '--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b','stream.bin','-o','rec.yuv']
        before=resource.getrusage(resource.RUSAGE_CHILDREN);t=time.monotonic()
        with (dest/'enc.log').open('wb')as log:subprocess.run(arg,cwd=dest,check=True,stdout=log,stderr=subprocess.STDOUT)
        usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu=usage.ru_utime+usage.ru_stime-before.ru_utime-before.ru_stime
        wall=time.monotonic()-t
        enc=(dest/'enc.log').read_text(errors='replace')
        assert ('DQ8-R1'in enc)==(side=='DQ8') and 'TS_FIXED_PREDICTOR=current'in enc and 'SignPred:4'in enc
        with (dest/'dec.log').open('wb')as log:
            subprocess.run([a/'DecoderApp','-b','stream.bin','-o','dec.yuv','--OutputBitDepth=10'],cwd=dest,check=True,stdout=log,stderr=subprocess.STDOUT)
        dec=(dest/'dec.log').read_text(errors='replace')
        assert len(re.findall(r'^POC\s+[0-9]+ .*?\[MD5:[\da-f,]+,\(OK\)\]',dec,re.M))==n
        hrec=fingerprint(dest/'rec.yuv')
        assert hrec==fingerprint(dest/'dec.yuv') and (dest/'rec.yuv').stat().st_size==w*h*3*n
        orig,=[x for x in expected if x['side']==side]
        psnr=re.findall(r'^POC\s+\d+ .*?\s(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\]',enc,re.M)
        assert len(psnr)==n
        hstream=fingerprint(dest/'stream.bin')
        row=dict(side=side,case=case,cmd=arg,seconds=cpu,elapsed=wall,encoder=fingerprint(exe/'EncoderApp'),
                 decoder=fingerprint(a/'DecoderApp'),bits=sum(int(r[0])for r in psnr),
                 yuv=[statistics.mean(double(z[j])for z in psnr)for j in (1,2,3)],
                 rec=hrec,stream=hstream,exact_repeat=hrec==orig['rec'] and hstream==orig['hash'])
        rows.append(row)
        print(side,row['bits'],row['yuv'],'match',row['exact_repeat'],flush=True)
        (dest/'result.json').write_text(json.dumps(row,indent=2))
    print('CPU change %+.3f%%'%(100*(rows[1]['seconds']/rows[0]['seconds']-1)))
if __name__=='__main__':main()
