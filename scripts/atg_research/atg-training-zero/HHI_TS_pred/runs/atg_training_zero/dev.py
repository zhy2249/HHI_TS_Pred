from runs import *
def readlog(log):
    x=P(log).read_text()
    a,b= (x.split('\nresult\n')+[x])[:2]
    def parse(l):
        return {k:(int(n),int(t)) for k,n,t in re.findall(r'sample=(\S+).*?current_bytes=(\d+) model_bytes=(\d+)',l)}
    return parse(a),parse(b)
def diff(c,k):return 100*(1-c[k][1]/c[k][0])
def pct(c,sel):
    used=[diff(c,k)for k,z in stored.items()if z['part']=='dev'and (sel=='both'or z['cfg']==sel)]
    assert len(used)==(4 if sel=='both'else 2)
    return st.mean(used)
def baseline():
 for m in (1,2,3):
    f=R/f'dev{m}.tsv'
    synced(f,''.join(v+'\n' for v in (R/f'A{m}.tsv').read_text().splitlines()if v.startswith('valid')))
    p=R/f'orig{m}.log'
    if not p.is_file():run(R,[train,'evaluate','--group',str(m),'--manifest',f],p)
def dev(show=True):
 tables=[]
 for m in (1,2,3):
    src=readlog(f'orig{m}.log')[1];reference=pct(src,'both')
    def add(c,name,variant):
        a=[pct(c,u)for u in ('LB','RA','both')]
        tables.append(dict(group=m,data=name,design=variant,lb=a[0],ra=a[1],mean=a[2],pct=100*a[2]/reference))
        if show:print(m,name,variant,*['%.3f'%z for z in a],'%.2f'%(100*a[2]/reference))
    add(src,'fixed','M1')
    add(readlog(R/'solve/prior'/f'A{m}/log')[0],'zero','zero')
    for variant in variants:
        for name in ('A','B','AB'):
            path=R/'solve'/variant/(name+str(m))
            if not (path/'done.json').exists():continue
            add(readlog(path/'log')[1],name,variant)
 return tables
if __name__=='__main__':baseline();dev()
