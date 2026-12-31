"""Replay one of the measured TQ7 LB3 points. Expects binary HHI/bin/release and raw 8-bit input."""
import hashlib,csv,re,sys,argparse,os,tempfile,subprocess
from pathlib import Path
home=Path(__file__).resolve().parent
def digest(x):return hashlib.sha256(x).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('project',type=Path);p.add_argument('yuv',type=Path)
 p.add_argument('--sequence',required=True,choices=['RaceHorsesC','FourPeople'])
 p.add_argument('--method',required=True,choices=['C2','N1','Current'])
 p.add_argument('--qp',required=True,type=int,choices=[22,27,32,37])
 p.add_argument('--center',action='store_true')
 p.add_argument('--out',type=Path,required=True)
 a=p.parse_args();root=a.project.resolve();dest=a.out.resolve()
 table='pilot' if a.center else 'fullres'
 if a.method=='N1'and not a.center:p.error('N1 has only the diagnostic center crop')
 with (home/'tables'/(table+'_signals.csv')).open()as fp:
    row,=[r for r in csv.DictReader(fp)if r['sequence']==a.sequence and int(r['qp'])==a.qp and r['method']==a.method]
 W,H=(832,480)if a.sequence=='RaceHorsesC'else (1280,720)
 wh=W*H;seek=int(row['start']);w,h,x,y=(int(row[k])for k in ['width','height','x','y'])
 with a.yuv.open('rb')as fp:
    fp.seek(seek*wh*3//2);chunk=fp.read(3*wh*3//2)
 if len(chunk)!=3*wh*3//2:raise ValueError('Input does not cover the selected window')
 if a.center:
    z=bytearray()
    for j in range(3):
        for off,r in [(0,1),(wh,2),(wh*5//4,2)]:
            for k in range(y//r,(y+h)//r):
                m=j*wh*3//2+off+k*W//r+x//r;z+=chunk[m:m+w//r]
    chunk=z
 if digest(chunk)!=row['hash']:raise ValueError('Input hash mismatch')
 dest.mkdir(parents=True,exist_ok=False)
 src=a.yuv.resolve()
 if a.center:
    src=dest/'input.yuv';src.write_bytes(chunk);seek=0
 cmd=[root/'bin/release/EncoderApp','-c',root/'cfg/encoder_lowdelay_nx2High.cfg','-c',root/'cfg/per-sequence'/(a.sequence+'.cfg'),'-i',src,'-fs',str(seek),'-f','3','-q',str(a.qp),'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','--OutputBitDepth=10','-b','loop.bin','-o','enc.yuv']
 if a.center:cmd+=['-wdt',str(w),'-hgt',str(h)]
 dec=[root/'bin/release/DecoderApp','-b','loop.bin','--OutputBitDepth=10','--SEIDecodedPictureHash=1','-o','dec.yuv']
 for args,log in [(cmd,'enc.log'),(dec,'dec.log')]:
    with (dest/log).open('wb')as fp:subprocess.run(args,cwd=dest,stdout=fp,stderr=fp,check=True)
 e=(dest/'enc.log').read_text();d=(dest/'dec.log').read_text()
 if a.method!='Current':
    tag='TQ7-'+a.method+'=0xD7A'+('2' if a.method=='C2' else '1')
    assert tag in e and tag in d
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',e)
 assert len(md)==3 and md==re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',d)
 assert digest((dest/'loop.bin').read_bytes())==row['stream']
 for fn in ['enc.yuv','dec.yuv']:assert digest((dest/fn).read_bytes())==row['output']
 print('PASS',row['sequence'],a.qp,a.method,row['bits'],'bits, reference and all three picture hashes matched')
if __name__=='__main__':
 if not __debug__:raise SystemExit('Do not disable Python assertions')
 main()
