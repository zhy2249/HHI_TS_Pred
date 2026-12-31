from pathlib import Path as P
import sys
V=P(__file__).resolve().parent;U=V.parents[1];B=U.parents[1]
Z=B/'atg-training-zero/HHI_TS_pred/runs/atg_training_zero'
sys.path.insert(0,str(Z))
from bank import *
Z=R
import recode as codec
import numpy as np,tempfile
J=B/'atg-tq4/HHI_TS_pred/runs/atg_tq4'
L=B/'atg-dq-retention/HHI_TS_pred/runs/atg_dq_retention'
ref=P.home()/'HHI/HHI_TS_pred/build/retrained-cabac-20261211-verified/reference-bin/DecoderApp'
assert sha(ref)=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
dev=['lowdelay_'+t+'_f3_q'+str(q) for t in ('RaceHorsesC_s160','FourPeople_s448')for q in (27,37)]
test=['BQMall_s137_f3_q32','Johnny_s333_f3_q32']
def case(k):
 name=k.removeprefix('lowdelay_').split('_')[0]
 start=int(k.split('_s')[1].split('_')[0]);qp=int(k.split('_q')[-1])
 seq=U/f'cfg/per-sequence/{name}.cfg';s=seq.read_text()
 val=lambda tag:re.search(r'^'+tag+r'\s*:\s*(\S+)',s,re.M)[1]
 src=P.home()/'videos'/('classC' if name in ('RaceHorsesC','BQMall')else'classE')/val('InputFile')
 w,h,fps=(int(val(key))for key in ('SourceWidth','SourceHeight','FrameRate'))
 if k in dev:
    u=load(L/f'anchors/{k}/receipt.json');f=P(u['cmd'][2]);assert sha(f)==u['input'];md=u['md5']
    log=f.parent/'encode.log';assert len(md)==3
 else:
    a=L/'validation'/k;u=load(a/'receipt.json');f=a/'trial.bin'
    assert sha(f)==u['hash']==u['current']
    log=a/'enc.log';md=re.findall(r'\[MD5:([0-9a-f,]+)\]',log.read_text());assert len(md)==3
 return dict(key=k,title=name,width=w,height=h,fps=fps,offset=start,qp=qp,src=src,stream=f,hashes=md,log=log)
def raw(k):
 m=case(k);n=m['width']*m['height']*3//2
 with m['src'].open('rb')as fp:fp.seek(n*m['offset']);return np.frombuffer(fp.read(n*3),np.uint8).reshape(3,-1)[:,:m['width']*m['height']].reshape(3,m['height'],m['width']).astype(np.int32)*4
def plane(k,f):
 m=case(k);n=m['width']*m['height']
 return np.fromfile(f,'<u2').reshape(3,3*n//2)[:,:n].reshape(3,m['height'],m['width']).astype(np.int32)
def word(k):
 p=L/'anchors'/k/'region.bin'
 assert sha(p)==load(p.with_name('receipt.json'))['sha']
 ar=np.fromfile(p,'<i4');i=0
 while i<len(ar):
    h=ar[i:i+16];i+=16;n=int(h[3])*int(h[4])
    b=ar[i:i+n*7].reshape(-1,7);i+=n*7
    yield tuple(map(int,h)),b
 assert i==len(ar)
def multipliers(k):
 d={}
 if k in dev:
    for row in (J/f'features/{k}/lam.txt').read_text().splitlines():
        p,x,y,t=row.split();d[int(p),int(x),int(y)]=float(t)
 else:
    p=L/f'validation/{k}/blocks.csv'
    for r in csvread(p):
        a=(int(r['poc']),int(r['x'])//128,int(r['y'])//128)
        if a in d:assert abs(d[a]-float(r['lam']))<1e-8
        d[a]=float(r['lam'])
 return d
def m1(g):return Z/f'compile{g}'
def wdir(k,g):return V/f'samples/{k}/{g}'
def prepare(k):
 m=case(k);a=wdir(k,0);a.mkdir(exist_ok=True,parents=True)
 src=m['stream'];buf=src.read_bytes();md=m['hashes']
 rec=a/'rec.yuv'
 codec.decoded(ref,src,a,md,'base',rec)
 if k in test:assert sha(rec)==load(L/f'validation/{k}/receipt.json')['recon']
 sse=[int(np.sum(e*e,dtype='i8'))for e in raw(k)-plane(k,rec)]
 info=dict(key=k,title=m['title'],start=m['offset'],qp=m['qp'],source=hashlib.sha256(raw(k).tobytes()).hexdigest(),stream=sha(src),sse=sse,rec=sha(rec),bits=old.count(buf))
 save(a/'meta.json',info)
 for g in (2,3):
    d=wdir(k,g);d.mkdir(exist_ok=True,parents=True)
    out=d/'stream.bin';app=m1(g)/'bin/release/DecoderApp'
    with tempfile.TemporaryDirectory(dir=d)as wd:
        wd=P(wd);(wd/'alt').mkdir()
        codec.decoded(Z/f'probes/{g}/reference',src,wd,md,'input')
        chk,db=old.rewrite(buf,wd,wd,3);assert chk==buf and not any(db)
        bits,db=old.rewrite(buf,wd,wd/'alt',3)
        marker=old.ids[f'prod{g}'][0];synced(out,old.signal(bits,marker))
        txt=codec.decoded(app,out,d,md,'native',wd/'native.yuv')
        assert sha(wd/'native.yuv')==info['rec']and f'group={g} identity=0x{marker:04X}'in txt
    save(d/'meta.json',dict(info,stream=sha(out),marker=f'{marker:04X}',bits=old.count(out.read_bytes()),decoder=sha(app)))
 print(k,'ok',info['bits'],len(list(word(k))),len(multipliers(k)),flush=True)
if __name__=='__main__':
 keys=dev if 'dev'in sys.argv else test
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(prepare,keys))
