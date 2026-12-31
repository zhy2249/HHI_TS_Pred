from taps104 import *
from collections import Counter
import math
def create():
    root=group('Menu');models=[]
    for phase in ('Taps','Axis'):
        s=json.loads((R/phase/'plan.json').read_text())
        if not (R/'quad'/phase).exists():(R/'quad'/phase).symlink_to(R/phase,target_is_directory=True)
        for name,k,id0 in s['modes']:
            assert k==4
            models.append(phase+'/'+name)
    write(root/'list.txt','\n'.join(models)+'\n')
    compile_cpp('menu104')
    subprocess.run([R/'menu104',R/'quad'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    sync()
def aggregate():
    folder=R/'Menu';stats={x['case']:x for x in rows(R/'cases.csv')if x['scope']in FITTING+DEV}
    assert len(stats)==29
    share=Counter();demand=Counter();count=Counter();gain=Counter();depth={}
    for key,y in stats.items():
        data=rows(folder/(key+'.csv'));assert len(data)==800
        train=y['scope']in FITTING
        w=(.52/21 if train else .48/8)
        for x in data:
            m=x['model'];g=int(x['family']);q=int(x['high']);h=int(x['depth'])
            va=m,g,q
            if va in depth:assert depth[va]==h
            depth[va]=h
            gain[va]+=100*w*float(x['price'])/float(y['bits'])
            if m=='Axis/wide':
                demand[g,q]+=int(x['events'])*(2 if y['qp']=='22'else 1)
                count[g,q]+=int(x['events'])
    total=sum(demand.values())
    opts=[]
    for g in range(20):
        a=[]
        for m in (folder/'list.txt').read_text().split():
            bank=R/m/f'{g}.code';v=list(decode(bank))
            for on in [True,False]:
                h=depth[m,g,0]if on else 0
                k=depth[m,g,1]
                e={(f,t)for _,_,key,_ in v for f,t in key}
                traffic=sum(demand[g,q]*(z+3*(z>0))for q,z in enumerate([h,k]))/total
                score=gain[m,g,1]+(gain[m,g,0] if on else 0.)
                a.append(dict(g=g,name=m,n=k,early=h,clock=int(any(f>=240 for f,t in e)),cost=traffic,reward=score))
        a.append(dict(g=g,name='off',n=0,early=0,clock=0,cost=0.,reward=0.))
        opts.append(a)
    dump(folder/'options.csv',sum(opts,[]));return opts
def plan(opts,clock,rate,cap):
    dp={0:(0,[])}
    for g,v in enumerate(opts):
        new={}
        for z in v:
            if z['clock']>clock:continue
            for n,(u,b) in dp.items():
                q=n+z['n'];value=u+z['reward']-rate*z['cost']
                if q>cap or (q in new and new[q][0]>=value):continue
                new[q]=value,b+[z]
        dp=new
    return max(dp.values(),key=lambda x:x[0])
def solve():
    root=group('Price');opts=aggregate()
    specs=[];info=[]
    for name,clk,k,cap in [('gain',1,0,344),('turn',1,.005,344),('light',1,.015,332),('rank',0,0,344),('pace',0,.005,344),('unit',0,.015,336),('tiny',0,.025,172)]:
        v,b=plan(opts,clk,k,cap)
        assert len(b)==20
        for i,z in enumerate(b):
            write(root/name/f'{i}.code',(R/z['name']/f'{i}.code').read_text()if z['n']else'4 0 5 3\n')
        write(root/name/'rules',' '.join(map(str,[x['early'] for x in b]+[0]*20))+'\n')
        dump(root/name/'origin.csv',b)
        s=dict(method=name,cap=cap,clock=clk,charge=k,dual=v,packets=sum(x['n']for x in b),proxy=sum(x['cost']for x in b),value=sum(x['reward']for x in b))
        assert abs(s['dual']+k*s['proxy']-s['value'])<1e-10
        print(s,flush=True);info.append(s);specs.append((name,4,0x7500+len(specs)+1))
    dump(root/'bounds.csv',info)
    seal('Price',specs,dict(taps=sha(T/'taps.inc'),cost=sha(R/'Menu/options.csv'),menu=sha(root/'bounds.csv')))
    replay('Price')
if __name__=='__main__':create();solve()
