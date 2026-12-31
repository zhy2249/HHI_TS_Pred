from replaycv import *
import numpy as np
def crop(name):
 m=F/'pilot'/name
 dest=m/'input.yuv'
 filename='RaceHorses'if name=='RaceHorsesC'else name
 buf=bytearray()
 with (P.home()/f'videos/classC/{filename}_832x480_{30 if name=="RaceHorsesC"else 50}.yuv').open('rb')as fi:
    for i in range(74):
        for a in (1,2,2):
            t=np.frombuffer(fi.read(832*480//a//a),np.uint8).reshape(480//a,832//a)
            buf.extend(t[176//a:304//a,352//a:480//a].tobytes())
 synced(dest,buf)
 if name=='RaceHorsesC':assert sha(dest)==sha(X/'pilot/Race128.yuv')
def smoke(spec):
 name,cfg,g=spec;f=opposite[membership[name]];n=9 if cfg=='LB' else 41
 path=F/'pilot'/name
 root=path/cfg;d=root/str(g);d.mkdir(exist_ok=True,parents=True)
 target=d/'receipt.json'
 if target.is_file():return load(target)
 app=model(g,f)/'bin'if g else refbin
 enc=app/'EncoderApp';dec=app/'DecoderApp'
 args=load(X/f'pilot/{cfg}/old0/command.json')
 args[0]=str(enc);args[2]=str(W/'cfg'/P(args[2]).name);args[4]=str(W/f'cfg/per-sequence/{name}.cfg');args[6]=str(path/'input.yuv')
 assert args[1::2][:3]==['-c','-c','-i']
 assert str(n)==args[args.index('-f')+1]
 assert sha(args[2])==sha(old.W/'cfg'/P(args[2]).name)
 save(d/'command.json',args)
 if g==0 and name=='RaceHorsesC':
    prev=Z1/f'macro0/{cfg}/encoded'
    assert sha(prev/'v.bin')==sha(X/f'pilot/{cfg}/old0/v.bin')
    for file in ('v.bin','enc.yuv','encode.log'):synced(d/file,(prev/file).read_bytes())
    enc=Z1/'macro0/HHI/bin/release/EncoderApp'
    args[0]=str(enc);save(d/'command.json',load(X/f'pilot/{cfg}/old0/command.json')[:0]+[str(enc)]+load(X/f'pilot/{cfg}/old0/command.json')[1:])
 else:
    with (d/'encode.log').open('wb')as out:subprocess.run(args,cwd=d,env=old.env(),stdout=out,stderr=out,check=True)
 text=(d/'encode.log').read_text();assert 'Total Time:'in text and 'SignPred:4'in text
 md=re.findall(r'\[MD5:([0-9a-f,]+)\]',text)
 assert len(md)==n,(spec,len(md))
 rec=d/'dec.yuv';out=codec.decoded(dec,d/'v.bin',d,md,'decoder',rec)
 assert sha(rec)==sha(d/'enc.yuv')==sha(root/'0/enc.yuv') and rec.stat().st_size==128*128*3*n
 wrong='';match='';tag='current';seek=0
 if g:
    writer,decoder,ident,stamp=inputs(f,g)
    assert dec==decoder
    tag=f'{stamp:016X}';assert f'identity=0x{ident:04X} weights={tag}'in text and f'weights={tag}'in out
    src=root/'0/v.bin';bs=src.read_bytes()
    (d/'alt').mkdir(exist_ok=True)
    codec.decoded(writer,src,d,md,'trace')
    body,steps=old.rewrite(bs,d,d,n)
    assert body==bs and not any(steps)
    stream,_=old.rewrite(bs,d,d/'alt',n)
    assert codec.signal(stream,ident,stamp)==(d/'v.bin').read_bytes()
    match='pass'
    t=subprocess.run([model(g,opposite[f])/'bin/DecoderApp','-b',d/'v.bin'],capture_output=True,cwd=d)
    assert t.returncode!=0 and b'E10 weight fingerprint mismatch'in t.stdout+t.stderr
    wrong='rejected'
    if cfg=='RA':
        units=old.nal((d/'v.bin').read_bytes());inds=[i for i,(_,u)in enumerate(units)if old.typ(u)==17];assert len(inds)==2
        synced(d/'cra.bin',b''.join(x+y for x,y in units[inds[1]:]))
        log=subprocess.check_output([dec,'-b',d/'cra.bin','-o',d/'cra.yuv','--OutputBitDepth=10','--SEIDecodedPictureHash=1'],cwd=d,env=old.env(),stderr=subprocess.STDOUT)
        seek=log.count(b'(OK)');assert seek==9 and (d/'cra.yuv').read_bytes()==rec.read_bytes()[32*128*128*3:]
 a=dict(group=g,fit=f if g else 'ref',sequence=name,cfg=cfg,frames=n,qp=37,md5=len(md),replay=match,other_model=wrong,cra=seek,tag=tag,source=sha(path/'input.yuv'),encoder=sha(enc),decoder=sha(dec),bits=old.count((d/'v.bin').read_bytes()),stream=sha(d/'v.bin'),rec=sha(rec))
 save(target,a);print(time.ctime(),name,cfg,g,'pass',flush=True);return a
def pilot(name,cfg):
 ref=smoke((name,cfg,0))
 return [ref]+[smoke((name,cfg,g))for g in ([1,2,3]if cfg=='LB'else[3])]
if __name__=='__main__':
 audit()
 titles=['RaceHorsesC','BasketballDrill']
 for name in titles:crop(name)
 with cf.ThreadPoolExecutor(3)as pool:
    jobs=[pool.submit(pilot,t,cfg)for t,cfg in [('BasketballDrill','RA'),('RaceHorsesC','LB'),('BasketballDrill','LB'),('RaceHorsesC','RA')]]
    a=[r for j in jobs for r in j.result()]
    write(F/'native.csv',a)
