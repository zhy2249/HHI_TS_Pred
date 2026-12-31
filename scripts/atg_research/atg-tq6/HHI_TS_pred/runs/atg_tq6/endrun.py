from rd6 import *
from pack6 import identities
from workload import analyze as work
def full():
 assert len(csvread(F/'native.csv'))==16
 print('checking combinations',flush=True)
 with cf.ThreadPoolExecutor(2)as pool:
    a=list(pool.map(combine,cases));write(F/'joint.csv',a)
    r=list(pool.map(lambda k:duplicate(k,True),cases));write(F/'duplicate.csv',r)
    w=[q for block in pool.map(work,cases)for q in block];write(F/'workload.csv',w)
 assert len(w)==72
 rows=[]
 for k in cases:
    for n in [1,2]:
        source=dest(n,k);z=load(source/'ok.json');y=image(k,source/'dec.yuv')
        orig=image(k,wdir(k,0)/'rec.yuv')
        def vcl(p):return [8*(len(pre)+len(msg))for pre,msg in old.nal(p.read_bytes())if old.typ(msg)&8]
        v=vcl(source/'loop.bin');b=vcl(capture(k)['stream'])
        assert v[0]==b[0]
        for j in range(3):
            rows.append(dict(key=k,arm='S'+str(n),poc=j,current_bits=b[j],bits=v[j],delta_bits=v[j]-b[j],Y=y[j,0],U=y[j,1],V=y[j,2],dY=y[j,0]-orig[j,0],dU=y[j,1]-orig[j,1],dV=y[j,2]-orig[j,2]))
 write(F/'frames6.csv',rows)
 analyse()
 print('ALL METRICS OK',flush=True)
def fallback():
 d=F/'fallback';d.mkdir(exist_ok=True)
 a=X/'pilot/LB/old0';cmd=load(a/'command.json')
 cmd[0]=str(exe(0,'EncoderApp'));cmd[2]=str(root6(0)/'cfg'/P(cmd[2]).name);cmd[4]=str(root6(0)/'cfg/per-sequence'/P(cmd[4]).name)
 if not (d/'receipt.json').exists():
    with (d/'encode.log').open('wb')as fp:subprocess.run(cmd,stdout=fp,stderr=fp,env=old.env(),cwd=d,check=True)
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',(d/'encode.log').read_text())
 assert len(md)==9 and sha(a/'v.bin')==sha(d/'v.bin')and sha(a/'enc.yuv')==sha(d/'enc.yuv')
 codec.decoded(exe(0),d/'v.bin',d,md,'current',d/'dec.yuv')
 assert sha(d/'dec.yuv')==sha(d/'enc.yuv')
 rec=dict(frames=9,matched=True,stream=sha(d/'v.bin'),recon=sha(d/'enc.yuv'),encoder=sha(exe(0,'EncoderApp')),decoder=sha(exe(0)))
 save(d/'receipt.json',rec);identities();print('fallback matched',flush=True)
if __name__=='__main__':
 if 'off'in sys.argv:fallback()
 if 'all'in sys.argv:full()
