from checkpoint7 import encode_at
from prepare7 import *
import oracle7,loop,allcurves
H=f/'native';H.mkdir(exist_ok=True)
methods={'N1':app,'off':ctrl,'ref':e_base}
def encpath(mode,which):return methods[mode]/('bin/release/'+which+'App')
def cross(dest,s,mode):
 b=encpath(mode,'Decoder')
 r=subprocess.run([b,'-b',s],cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=old.env())
 t=r.stdout.decode(errors='replace');synced(dest/('reject_'+mode+'.log'),t)
 assert r.returncode!=0 and ('TQ7' in t and ('Private' in t or 'requires its' in t or 'Missing TQ7' in t or 'Wrong TQ7' in t)),(r.returncode,t[-420:])
def run7(k,mode='N1',mini=False,ra=False):
 m=feedback4.info(k)if k not in test else case(k)
 cfg=methods[mode];enc,dec=[encpath(mode,n)for n in ['Encoder','Decoder']]
 d=H/('smokeRA'if ra else 'smokeLB'if mini else k)/mode;d.mkdir(exist_ok=True,parents=True)
 args=oracle7.cmd(k,enc,cfg);n=3
 if ra:args[2]=str(cfg/'cfg/encoder_randomaccess_nx2High.cfg');n=5;args[args.index('-f')+1]=str(n)
 if mini:
    h,w=m['height'],m['width'];size=w*h*3//2
    with m['src'].open('rb')as fp:fp.seek(m['offset']*size);x=np.frombuffer(fp.read(n*size),np.uint8).reshape(n,-1)
    with (d/'crop.yuv').open('wb')as fp:
        for row in x:
            for j,(o,r) in enumerate([(0,1),(w*h,2),(w*h*5//4,2)]):
                row[o:o+w*h//(r*r)].reshape(h//r,w//r)[32//r:160//r,64//r:320//r].tofile(fp)
    args[args.index('-fs')+1]='0';args[args.index('-i')+1]='crop.yuv';args+=['-wdt','256','-hgt','128']
 plan=dict(cmd=args,encoder=sha(enc),decoder=sha(dec),cfg=sha(args[2]),seq=sha(args[4]))
 print(time.ctime(),'start',mode,d.parent.name,flush=True)
 if (d/'done.json').exists():assert load(d/'plan.json')==plan;return load(d/'done.json')
 save(d/'plan.json',plan)
 encode_at(d,args,old.env())
 t=(d/'enc.log').read_text();ident={'N1':'TQ7-N1=0xD7A1','off':'TQ7=0','ref':'NextSoftware2'}[mode]
 assert ident in t and 'Total Time:'in t,t[-520:]
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',t);assert len(md)==n
 b=d/'loop.bin';y=d/'dec.yuv'
 tx=codec.decoded(dec,b,d,md,'decode',y)
 assert ident in tx and sha(y)==sha(d/'enc.yuv')
 r=dict(key=k,mode=mode,n=n,qp=m['qp'],bits=old.count(b.read_bytes()),md5=len(md),recon=sha(y),stream=sha(b),enc=sha(enc),dec=sha(dec))
 if mini and mode!='ref':cross(d,b,('off'if mode=='N1'else'N1'))
 if mode=='off'and not mini:
    assert r['stream']==sha(m['stream'])and r['recon']==load(wdir(k,0)/'meta.json')['rec']
 save(d/'done.json',r)
 print(time.ctime(),'verified',mode,d.parent.name,r['bits'],flush=True)
 return r
def smoke():
 with cf.ThreadPoolExecutor(3)as p:s=list(p.map(lambda mode:run7(test[0],mode,True),['N1','ref','off']))
 for a in ['stream','recon']:assert s[1][a]==s[2][a]and s[0][a]!=s[1][a]
 write('smoke.csv',s)
if __name__=='__main__':
 if 'ref'in sys.argv:run7(dev[1],'off')
 if 'smoke'in sys.argv:smoke()
 if 'lb'in sys.argv:
    with cf.ThreadPoolExecutor(6)as pool:rows=list(pool.map(run7,feedback4.cases()))
    write('native.csv',rows)
 if 'ra'in sys.argv:run7(test[0],'N1',True,True)
