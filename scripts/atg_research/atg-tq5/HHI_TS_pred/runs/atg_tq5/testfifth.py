from allcurves import *
def control(k):
 cfg=root(3,5);dec=cfg/'bin/release/DecoderApp';enc=dec.with_name('EncoderApp')
 m=info(k)
 d=V/f'no_mark/{k}';d.mkdir(exist_ok=True,parents=True)
 cmd=load(V/f'loop/{k}/plan.json')['cmd']
 cmd[0]=str(enc);cmd[2]=str(cfg/'cfg'/P(cmd[2]).name);cmd[4]=str(cfg/'cfg/per-sequence'/P(cmd[4]).name)
 assert cmd[cmd.index('-q')+1]==str(m['qp'])
 save(d/'job.json',dict(cmd=cmd,encoder=sha(enc),decoder=sha(dec)))
 if not (d/'completed.enc').is_file()or (d/'completed.enc').read_text()!=sha(enc):
    print(time.ctime(),k,'start',flush=True)
    with (d/'encode.log').open('wb')as fp:subprocess.run(cmd,cwd=d,env=old.env(),stdout=fp,stderr=fp,check=True)
    synced(d/'completed.enc',sha(enc))
 t=(d/'encode.log').read_text()
 assert 'TQ5 F5 identity=0xD553 reference_feedback=1'in t and 'Total Time:'in t
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',t);assert len(md)==3
 out=codec.decoded(dec,d/'loop.bin',d,md,'decode',d/'dec.yuv')
 assert 'identity=0xD553'in out and sha(d/'enc.yuv')==sha(d/'dec.yuv')
 tagonly=retag((wdir(k,3)/'stream.bin').read_bytes(),3,2)
 synced(d/'support.bin',tagonly)
 codec.decoded(root(3,2)/'bin/release/DecoderApp',d/'support.bin',d,m['hashes'],'support',d/'support.yuv')
 z=3*m['width']*m['height']
 assert (d/'dec.yuv').read_bytes()[:z]==(d/'support.yuv').read_bytes()[:z]
 vcl=lambda raw:next(u for pre,u in old.nal(raw)if old.typ(u)&8)
 assert vcl(tagonly)==vcl((d/'loop.bin').read_bytes())==vcl((V/f'loop/{k}/loop.bin').read_bytes())
 bits=old.count((d/'loop.bin').read_bytes());check=dict(key=k,frames=3,qp=m['qp'],tag='D553',encoder=sha(enc),decoder=sha(dec),stream=sha(d/'loop.bin'),reconstruction=sha(d/'dec.yuv'),firstVCL=True,md5=len(md),bits=bits)
 save(d/'ok.json',check);print(time.ctime(),k,'pass',bits,flush=True)
 return check
def calc():
 import loop
 loop.case=info
 src=csvread('short_signals.csv')
 data=[];fl=[]
 for k in cases():
    m=info(k);d=V/f'no_mark/{k}'
    for arm,f,y in [('Current',m['stream'],wdir(k,0)/'rec.yuv'),('J3-Add',wdir(k,3)/'stream.bin',wdir(k,0)/'rec.yuv'),('J3-Add+F1',V/f'local/{k}/31/stream.bin',V/f'local/{k}/31/rec.yuv'),('J3-Add+F2',d/'support.bin',d/'support.yuv'),('J3-Add+F3',V/f'loop/{k}/loop.bin',V/f'loop/{k}/dec.yuv'),('J3-Add+F5',d/'loop.bin',d/'dec.yuv')]:
        vec=metrics(k,y);pts=vec.mean(0);b=old.count(f.read_bytes());fg=frame_bits(f.read_bytes())
        if arm=='J3-Add+F5':
            line=re.findall(r'^\s*3\s+a\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)',(d/'encode.log').read_text(),re.M)
            assert np.max(abs(pts-np.asarray(line[0][1:],float)))<.00006
        data.append(dict(key=k,sequence=m['title'],method=arm,qp=m['qp'],start=m['offset'],frames=3,bits=b,rate_kbps=b*m['fps']/3000,Y=pts[0],U=pts[1],V=pts[2],stream=sha(f),output=sha(y),native=int(arm in ('Current','J3-Add+F3','J3-Add+F5'))))
        for j,s in enumerate(vec):fl.append(dict(key=k,method=arm,poc=j,VCL_bits=fg[j],Y=s[0],U=s[1],V=s[2]))
 write(V/'ablation_signals.csv',data);write(V/'ablation_frames.csv',fl)
 direct(data,[('J3-Add','J3-Add+F5'),('J3-Add+F5','J3-Add+F3'),('J3-Add','J3-Add+F2'),('J3-Add+F2','J3-Add+F1'),('J3-Add+F2','J3-Add+F5'),('Current','J3-Add+F5')],'ablation')
if __name__=='__main__':
 if 'run' in sys.argv:
    with cf.ThreadPoolExecutor(6)as pool: r=list(pool.map(control,cases()))
    write(V/'control.csv',r)
 calc()
