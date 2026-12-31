from transfer import *
import resource
def once(k,g,e,core,n,order,sub):
 app=exe(g,e);inp=stream(k,g,e);wd=folder(k,g,e)
 args=['taskset','-c',str(core),app,'-b',inp,'--SEIDecodedPictureHash=1']
 with (wd/'timing.txt').open('wb')as f:
    start=time.perf_counter()
    t=subprocess.Popen(args,cwd=wd,env=old.env(),stdout=f,stderr=f)
    _,code,u=os.wait4(t.pid,0);t.returncode=os.waitstatus_to_exitcode(code)
    duration=time.perf_counter()-start
 txt=(wd/'timing.txt').read_text()
 assert t.returncode==0 and txt.count('(OK)')==32 and (g==0 or f'identity=0x{marker(g,e):04X}'in txt),(k,g,e,txt[-160:])
 c=load(wd/'ok.json')
 assert c['decoder']==sha(app)and c['stream']==sha(inp)
 return dict(key=k,title=c['sequence'],qp=c['qp'],core=core,group=g,rule=e,round=n,position=order,cpu=u.ru_utime+u.ru_stime,elapsed=duration,rss=u.ru_maxrss,verified=32,suite=sub)
def run(core):
 usekeys=[k for k in keys if ('PartyScene'in k)==(core==2)and k.endswith(('q22','q37'))]
 samples=[]
 for k in usekeys:
    for g,e in variants:once(k,g,e,core,0,0,'warm')
 for n in (1,2,3,4):
    a=[(0,0),(2,0),(2,1),(3,0),(3,1),(3,2)]
    if n>=3:a=a[3:]+a[:3]
    if n%2==0:a=a[::-1]
    for k in usekeys if n%2 else usekeys[::-1]:
        for i,(g,e)in enumerate(a):
            v=once(k,g,e,core,n,i,'actual');samples.append(v)
            write(V/f'clock{core}.csv',samples)
        print(time.ctime(),core,k,n,flush=True)
 return samples
def summarise():
 a=[r for ix in (2,8)for r in csvread(V/f'clock{ix}.csv')]
 assert len(a)==96
 write(V/'clock.csv',a)
 c=[]
 for k in sorted(set(z['key']for z in a)):
    values={}
    for g,e in variants:
        v=[float(r['cpu'])for r in a if r['key']==k and (int(r['group']),int(r['rule']))==(g,e)]
        assert len(v)==4
        values[g,e]=st.median(v);c.append(dict(key=k,group=g,rule=e,seconds=st.median(v),low=min(v),high=max(v),current=st.median(v)/values[0,0]*100,own=st.median(v)/values[g,0]*100))
 write(V/'cost.csv',c)
 total={(g,e):sum(z['seconds']for z in c if (z['group'],z['rule'])==(g,e))for g,e in variants}
 for (g,e),v in total.items():print(g,e,v,v/total[0,0],v/total[g,0])
if __name__=='__main__':
 if 'run'in sys.argv:
    with cf.ThreadPoolExecutor(2)as pool:list(pool.map(run,(2,8)))
 summarise()
