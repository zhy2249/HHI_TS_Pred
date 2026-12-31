from loop import *
from concurrent.futures import ThreadPoolExecutor
records={s['case']:s for s in csvread(old.E/'cases.csv')if s['scope']=='hold'}
route={s.split()[1]:P(s.split()[3])for s in (old.E/'files.txt').read_text().splitlines()if s.split()[0]=='hold'}
def cases():
 return [f'lowdelay_{t}_f3_q{q}'for q in (22,27,32,37) for t in ('RaceHorsesC_s160','FourPeople_s448')]
def baseline(k):
 item=records[k];f=route[k];src=f/'input.bin';digest=item['sha256'];v=load(f/'ready.json')
 assert sha(src)==v['hash']==digest and len(v['md5'])==3
 if k in dev:
    assert v['md5']==case(k)['hashes']and case(k)['stream']==src
    return
 output=wdir(k,0);output.mkdir(exist_ok=True,parents=True)
 raw=src.read_bytes();rec=output/'rec.yuv'
 codec.decoded(ref,src,output,v['md5'],'ref',rec)
 save(output/'meta.json',dict(key=k,stream=digest,rec=sha(rec),bits=old.count(raw)))
 g=3;d=wdir(k,g);d.mkdir(exist_ok=True,parents=True);bs=d/'stream.bin'
 with tempfile.TemporaryDirectory(dir=d)as work:
    t=P(work);(t/'alt').mkdir()
    codec.decoded(Z/'probes/3/reference',src,t,v['md5'],'trace')
    same,o=old.rewrite(raw,t,t,3);assert same==raw and not any(o)
    coded,changes=old.rewrite(raw,t,t/'alt',3)
    synced(bs,old.signal(coded,marker(g,0)))
    codec.decoded(m1(g)/'bin/release/DecoderApp',bs,d,v['md5'],'native',t/'base.yuv')
    assert sha(rec)==sha(t/'base.yuv')
 save(d/'meta.json',dict(key=k,stream=sha(bs),rec=sha(rec),bits=old.count(bs.read_bytes())))
 out=V/f'local/{k}/31';out.mkdir(exist_ok=True,parents=True)
 synced(out/'stream.bin',retag(bs.read_bytes(),3,1))
 codec.decoded(root(3)/'bin/release/DecoderApp',out/'stream.bin',out,v['md5'],'decode',out/'rec.yuv')
def info(k):
 if k in dev:return case(k)
 r=records[k];m=case(dev[1]if 'Race' in k else dev[3])
 m.update(key=k,qp=int(r['qp']),stream=route[k]/'input.bin',log=route[k]/'encode.log',hashes=load(route[k]/'ready.json')['md5'])
 return m
def whole(k):
 import loop
 baseline(k)
 loop.case=info
 return loop.runloop(k)
if __name__=='__main__':
 assert len(cases())==8 and len(records)==8 and set(cases())==set(records)
 for k in cases():
    assert sha(route[k]/'input.bin')==records[k]['sha256']
 save(V/'feedback4-plan.json',dict(locked=sha(V/'rules.md'),reason='Two QP37 closed-loop bitrate and distortion moves have mixed signs. Fixed two development windows extended to their four QPs. 18 new native frames.',source=sha(root(3,3)/'bin/release/EncoderApp'),cases=cases(),original={k:records[k]['sha256']for k in cases()}))
 with ThreadPoolExecutor(6)as pool:rows=list(pool.map(whole,cases()))
 write(V/'closed.csv',rows)
