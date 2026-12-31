from native7 import *
import os
def small(job):
 k,mode=job
 i=feedback4.info(k)
 d=f/'center'/k/mode;d.mkdir(parents=True,exist_ok=True)
 enc=encpath(mode,'Encoder');dec=encpath(mode,'Decoder')
 args=oracle7.cmd(k,enc,methods[mode]);n=3
 h,w=i['height'],i['width'];size=w*h*3//2;W=H=128
 left,top=(w-W)//4*2,(h-H)//4*2
 with i['src'].open('rb')as fp:fp.seek(i['offset']*size);src=np.frombuffer(fp.read(n*size),np.uint8).reshape(n,-1)
 with (d/'crop.yuv').open('wb')as fp:
    for row in src:
        for o,r in [(0,1),(w*h,2),(w*h*5//4,2)]:
            row[o:o+w*h//(r*r)].reshape(h//r,w//r)[top//r:(top+H)//r,left//r:(left+W)//r].tofile(fp)
 args[args.index('-fs')+1]='0';args[args.index('-i')+1]='crop.yuv';args+=['-wdt',str(W),'-hgt',str(H)]
 plan=dict(cmd=args,encoder=sha(enc),decoder=sha(dec),cfg=sha(args[2]),seq=sha(args[4]),raw=sha(d/'crop.yuv'))
 if (d/'done.json').exists():
    assert load(d/'plan.json')==plan
    q=load(d/'done.json');assert q['stream']==sha(d/'loop.bin')and q['recon']==sha(d/'enc.yuv')==sha(d/'dec.yuv');return q
 save(d/'plan.json',plan)
 with (d/'enc.log').open('wb')as fp:subprocess.run(args,cwd=d,env=old.env(),stdout=fp,stderr=fp,check=True)
 t=(d/'enc.log').read_text();assert 'Total Time:' in t
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',t);assert len(md)==n
 s=d/'loop.bin';y=d/'dec.yuv';txt=codec.decoded(dec,s,d,md,'decode',y)
 assert sha(y)==sha(d/'enc.yuv');ident={'C2':'TQ7-C2=0xD7A2','N1':'TQ7-N1=0xD7A1','ref':'NextSoftware2','off':'TQ7=0'}[mode];assert ident in t and ident in txt
 m=W*H;xp=np.fromfile(d/'crop.yuv','u1').astype(float).reshape(n,-1)*4;rp=np.fromfile(y,'<i2').reshape(n,-1)
 def ps(x,y):return 10*np.log10(1020**2/np.mean((xp[:,x:y]-rp[:,x:y])**2,1))
 vec=np.stack([ps(0,m),ps(m,m+m//4),ps(m+m//4,m*3//2)],1)
 signals=vec.mean(0);bits=old.count(s.read_bytes())
 v=re.findall(r'^\s*3\s+a\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)',t,re.M)
 assert len(v)==1 and np.max(np.abs(signals-np.array(v[0][1:],float)))<.00006
 result=dict(key=k,method='Current' if mode=='ref'else mode,sequence=i['title'],qp=i['qp'],start=i['offset'],left=left,top=top,width=W,height=H,frames=n,md5=n,bits=bits,rate_kbps=bits*i['fps']/3000,Y=signals[0],U=signals[1],V=signals[2],stream=sha(s),recon=sha(y),raw=plan['raw'],cpu_s=float(re.search(r'Total Time:\s+([\d.]+)',t)[1]))
 save(d/'done.json',result)
 for p in d.iterdir():
    if p.is_file():
        with p.open('rb')as fp:os.fsync(fp.fileno())
 print(time.ctime(),k,mode,bits,flush=True)
 return result
if __name__=='__main__':
 order=[(k,m) for m in ['N1','ref']for k in feedback4.cases()]
 with cf.ThreadPoolExecutor(10)as pool:pts=list(pool.map(small,order))
 allcurves.V=f;allcurves.ledger.self_test();allcurves.direct(pts,[('Current','N1')],'center');write('center_signals.csv',pts)

light=small
