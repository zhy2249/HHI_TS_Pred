"""One predeclared transfer check. All five modes use the final binary and common configuration."""
import subprocess,os,sys,json,re,statistics,time
from pathlib import Path
from validate import decode
from streams import sha,count
from ledger import dump,summary
from point import run
from concurrent.futures import ThreadPoolExecutor
def main(root,exe,out):
    base=root/'ra'
    def work(i):
        run(base,exe/'EncoderApp','BQMall',400,3,37,i,'randomaccess')
    with ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(work,[3,0,4,1,2]))
    rows=[]
    for i in range(5):
        p=base/'randomaccess_BQMall_s400_f3_q37'/f'v{i}'
        path=p/'stream.bin';blob=path.read_bytes()
        marks,yuv,sec=summary(p/'encode.log',3,blob,60)
        md5=decode(exe/'DecoderApp',path,i,3,p/'decode.log',p/'decoded.yuv')
        assert md5==[t[-1] for t in marks]
        rec=sha((p/'rec.yuv').read_bytes())
        if not i:cmp=rec;expected=marks;original=count(blob)
        if i==1:e41=count(blob)
        assert marks==expected and rec==cmp==sha((p/'decoded.yuv').read_bytes())
        rows.append(dict(title='BQMall',class_id='C',config='RA_HIGH',start=400,frames=3,qp=37,mode=i,bits=count(blob),
            file_bits=len(blob)*8,rate_kbps=count(blob)*.02,y=yuv[0],u=yuv[1],v=yuv[2],encoder_s=sec,net=original-count(blob),
            extra_e41='' if not i else e41-count(blob),md5_ok=3,source=str(path.relative_to(root)),sha256=sha(blob),rec_sha256=rec))
    dump(out/'other_config.csv',rows)
    for r in rows:print(r['mode'],r['net'],r['encoder_s'])
if __name__=='__main__':main(*map(Path,sys.argv[1:4]))
