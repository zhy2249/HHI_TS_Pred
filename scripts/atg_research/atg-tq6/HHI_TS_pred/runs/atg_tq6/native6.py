from functional import *
import itertools
stamp=lambda m:f'TQ6 S{m} E10=0 identity=0xD66{m}'
cases=hist.cases()
def dest(m,k):return F/'native'/f'S{m}'/k
def first(buf):return next(u for a,u in old.nal(buf)if old.typ(u)&8)
def capture(k):
 return hist.info(k)
def image(k,v):
 return lp.metrics(k,v)
def do(job):
 m,k=job;a=capture(k);folder=dest(m,k);folder.mkdir(exist_ok=True,parents=True)
 enc=exe(m,'EncoderApp');dec=exe(m)
 if (folder/'ok.json').is_file():
    r=load(folder/'ok.json');assert r['decoder']==sha(dec)and r['encoder']==sha(enc)and r['stream']==sha(folder/'loop.bin')and r['output']==sha(folder/'dec.yuv')==sha(folder/'enc.yuv')
    return r
 prev=load(V/f'loop/{k}/plan.json')['cmd']
 cmd=prev[:];cmd[0]=str(enc);cmd[2]=str(root6(m)/'cfg'/P(cmd[2]).name);cmd[4]=str(root6(m)/'cfg/per-sequence'/P(cmd[4]).name)
 assert all(sha(cmd[i])==sha(prev[i])for i in (2,4))
 assert [int(cmd[cmd.index(y)+1])for y in ('-fs','-q','-f')]==[a['offset'],a['qp'],3]
 plan=dict(cmd=cmd,encoder=sha(enc),decoder=sha(dec),anchor=sha(a['stream']),freeze=sha('freeze.md'),goal=sha(W6/'docs/external_inputs/TQ6.md'))
 save(folder/'job.json',plan)
 print(time.ctime(),k,m,'start',flush=True)
 if not (folder/'encoded.json').exists():
    with (folder/'encode.log').open('wb')as fp:subprocess.run(cmd,env=old.env(),cwd=folder,stdout=fp,stderr=fp,check=True)
    save(folder/'encoded.json',plan)
 else:assert load(folder/'encoded.json')==plan
 text=(folder/'encode.log').read_text()
 assert stamp(m)in text and 'Total Time:' in text, (k,m,text[:290])
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',text);assert len(md)==3
 stream=folder/'loop.bin';v=folder/'dec.yuv'
 out=codec.decoded(dec,stream,folder,md,'native',v)
 assert stamp(m)in out and sha(v)==sha(folder/'enc.yuv')
 src=a['stream'].read_bytes();b=stream.read_bytes()
 assert first(src)==first(b),(k,m,'frame0 VCL')
 if k in dev:
    want=F/f'shadow/{k}/Y{m}.i16';N=a['width']*a['height']
    assert want.read_bytes()[:N*2]==v.read_bytes()[:N*2],(k,m,'first Y')
 q=image(k,v);avg=q.mean(0)
 summary=re.findall(r'^\s*3\s+a\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)',text,re.M)
 bits=old.count(b)
 assert len(summary)==1 and np.max(np.abs(np.asarray(summary[0],float)-[bits*a['fps']/3000,*avg]))<.00006
 r=dict(profile=f'S{m}',key=k,title=a['title'],start=a['offset'],frames=3,qp=a['qp'],bits=bits,rate_kbps=bits*a['fps']/3000,Y=avg[0],U=avg[1],V=avg[2],md5=3,firstVCL=True,firstY='matched'if k in dev else'no shadow',anchor=sha(a['stream']),output=sha(v),stream=sha(stream),encoder=sha(enc),decoder=sha(dec),tag=f'D66{m}')
 save(folder/'ok.json',r);print(time.ctime(),m,k,'PASS',bits,flush=True);return r
def plan():
 lock()
 for m in (1,2):
    q=csvread(F/f'check{m}.csv');assert len(q)==6 and all(int(a['mismatches'])==0 for a in q)
 o=dict(scope='S1 and S2 only. Direct native runs from raw, 3 frames, two development titles, normal closed-loop. S3 exact recomputation via retagged S1 for decoding only.',inputs={k:sha(capture(k)['stream'])for k in cases},freeze=sha('freeze.md'),build={f'{m}-{a}':sha(exe(m,a))for m in (1,2)for a in ['EncoderApp','DecoderApp']})
 if (F/'native_plan.json').exists():assert o==load(F/'native_plan.json')
 else:save(F/'native_plan.json',o)
if __name__=='__main__':
 plan()
 jobs=[(m,k)for q in (37,22,27,32)for k in cases if k.endswith('q'+str(q))for m in [1,2]]
 with cf.ThreadPoolExecutor(7)as pool:
    task=[pool.submit(do,item)for item in jobs]
    try:
        for p in cf.as_completed(task):p.result()
    except BaseException:
        for p in task:p.cancel()
        raise
 write(F/'native.csv',[p.result()for p in task])
