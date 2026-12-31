from verifyset import *
import statistics as st
arm=['ref','old1','prod1','old2','prod2','old3','prod3']
def seconds(k,name,round0,slot,core):
 p=R/'clock'/k/f'{round0}_{name}.json'
 z=cases[k];exe=app(name)/'DecoderApp';stamp=load(R/'verify'/name/k/'complete.json')
 if p.exists():
    a=load(p);assert a['stream']==stamp['stream']and a['exe']==stamp['codec']and a['slot']==slot
    return a
 d=p.parent;d.mkdir(exist_ok=True,parents=True)
 src=getstream(name,k)
 assert sha(src)==stamp['stream']and stamp['codec']==sha(exe)
 _,md=checks(z)
 f=d/f'{round0}_{name}.txt'
 time0=time.monotonic()
 with open(f,'wb')as log:
    proc=subprocess.Popen(['taskset','-c',str(core),exe,'-b',src,'--SEIDecodedPictureHash=1'],stdout=log,stderr=subprocess.STDOUT,env=env(),cwd=d)
    _,s,u=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(s)
 elapsed=time.monotonic()-time0
 a=f.read_text(errors='replace')
 hit=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',a)
 assert proc.returncode==0 and hit==md and len(hit)==z['n']
 if stamp['marker']:assert 'identity=0x'+stamp['marker']in a
 result=dict(case=k,name=name,round=round0,slot=slot,cpu=u.ru_utime+u.ru_stime,user=u.ru_utime,system=u.ru_stime,wall=elapsed,
    maxrss_kib=u.ru_maxrss,core=core,frames=z['n'],md5=len(hit),exe=stamp['codec'],stream=stamp['stream'],boot=P('/proc/sys/kernel/random/boot_id').read_text().strip())
 put(p,result)
 return result
def group(k):
 return arm+(['old0','prod0']if cases[k]['q']in (22,37)else [])
def lane(i,allkeys):
 core=[2,8][i]
 keys=allkeys[i::2]
 for ri in [-1,0,1,2,3]:
    part=keys[:1] if ri==-1 else (keys if ri%2==0 else keys[::-1])
    for k in part:
        seq=group(k);s=(3*allkeys.index(k)+ri//2*2)%len(seq)
        seq=seq[s:]+seq[:s]
        if ri%2:seq.reverse()
        v=[seconds(k,name,ri,j,core)for j,name in enumerate(seq)]
        print(time.ctime(),core,ri,k,len(v),flush=True)
def analysis():
 obs=[];pt=[];ss=[]
 for k,z in cases.items():
    if z['role']!='test':continue
    mm={};a=[]
    for name in group(k):
        q=[load(R/'clock'/k/f'{ri}_{name}.json')for ri in range(4)]
        a+=q;obs+=q;mm[name]=st.median(x['cpu']for x in q)
    assert len({r['core']for r in a})==1
    for name in mm:
        g=[r for r in a if r['name']==name]
        vs='old'+name[-1]if name.startswith('prod')else'ref'
        base=[r['cpu']for r in a if r['name']=='ref']
        ratios=[100*r['cpu']/v for r,v in zip(g,base)]
        pt.append(dict(config=z['cfg'],title=z['title'],qp=z['q'],case=k,method=name,core=g[0]['core'],cpu_s=mm[name],
            ref_s=mm['ref'],ratio=100*mm[name]/mm['ref'],paired=vs,paired_s=mm[vs],paired_pct=100*(mm[name]/mm[vs]-1),
            min_cycle_pct=min(ratios),max_cycle_pct=max(ratios),runs=4))
 for cfg in ['LB','RA','both']:
    for name in arm+['old0','prod0']:
        for title in ['all','BQMall','Johnny']:
            g=[x for x in pt if (cfg=='both'or x['config']==cfg)and(title=='all'or x['title']==title)and x['method']==name]
            a,b,d=[sum(r[z]for r in g)for z in ('ref_s','cpu_s','paired_s')]
            cycles=[]
            for ri in range(4):
                cur,t=[sum(r['cpu']for r in obs if r['round']==ri and r['name']==n and r['case']in [p['case'] for p in g])for n in ('ref',name)]
                cycles.append(100*t/cur)
            ss.append(dict(config=cfg,title=title,method=name,n=len(g),current_s=a,measured_s=b,ratio=100*b/a,point_mean=st.mean(x['ratio']for x in g),paired=g[0]['paired'],paired_s=d,paired_pct=100*(b/d-1),min_round=min(cycles),max_round=max(cycles),worst_pct=max(x['ratio']for x in g)))
            if title=='all':print(cfg,name,len(g),round(a,3),round(b,3),round(100*b/a,3),'paired',round(100*(b/d-1),3))
 assert len(obs)==512 and len(pt)==128
 for k,v in [('clock_rounds',obs),('clock_point',pt),('clock_summary',ss)]:save(R/'results'/(k+'.csv'),v)
if __name__=='__main__':
 if 'run'in sys.argv:
    keys=sorted((k for k,z in cases.items()if z['role']=='test'),key=lambda k:(cases[k]['cfg'],cases[k]['q'],cases[k]['title']))
    assert all((R/'verify'/m/k/'complete.json').exists() for m in methods for k in keys)
    with cf.ThreadPoolExecutor(2)as pool:list(pool.map(lambda i:lane(i,keys),[0,1]))
 analysis()
