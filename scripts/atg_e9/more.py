"""Explicit subset of existing traces, with independent integer paths for all candidates."""
from foundation import *
import price9,shutil,land,check_native,time
from remux import signal,rewrite
def paths():
    for line in (r/'cases.txt').read_text().splitlines():
        name,k,n,root=line.split()
        if name in ['dev32','unseen32','market','freshB']:
            yield name,k,int(n),Path(root)/'data'/k
def extend(tag):
    d=r/'ce'
    entry=d/(tag+'.txt')
    assert entry.exists()
    base=r/'cases.txt'
    old=base.read_text().splitlines()
    existing={v.split()[1]:v for v in old}
    for line in entry.read_text().splitlines():
        n,key,frames,f=line.split();assert n==tag and f==str(d)
        if key in existing:assert line==existing[key]
        else:old.append(line)
    update=base.with_suffix('.next');update.write_text('\n'.join(old)+'\n');update.replace(base)
def refresh(scope):
    ck=rows(result/'replay.csv');old={v['key']:v for v in ck}
    for sc,k,n,p in paths():
        if sc!=scope:continue
        raw=(p/'input.bin').read_bytes();trial=signal(rewrite(raw,p,r/'rows'/k,n)[0],0xe855)
        cur=dict(scope=sc,key=k,n=n,current=count(raw),m=count(trial),hash=bytedigest(trial))
        if k in old:assert cur['hash']==old[k]['hash']
        else:ck.append(cur)
    save(result/'replay.csv',ck)
def call(group,mode='fast'):
    extend(group)
    with futures.ThreadPoolExecutor(2)as pool:
        list(pool.map(land.run,[v for v in paths()if v[0]==group]))
    print('observations done',group,flush=True)
    def invoke(exe,*args):
        subprocess.run([r/exe,r,group,*args],check=True,env=dict(os.environ,OMP_NUM_THREADS='3'))
        subprocess.run(['sync','-f',r],check=True)
    invoke('basis')
    refresh(group)
    invoke('prj','s1')
    price9.cases=paths
    price9.digits['PartyScene']=50;price9.digits['KristenAndSara']=60;price9.digits['MarketPlace']=60
    methods=[('s1_'+key,'s1_'+key,0xe912+i)for i,key in enumerate(('full','med','lite'))]
    if mode=='all':
        invoke('geo','simple','R0')
        invoke('geo','ground','geoA')
        methods.extend([('R0','R0',0xe911),('geoA','geoA',0xe903)])
    price9.rates9(methods,r/('evaluation_'+group),[group],True)
    print('evaluation finished',group,flush=True)
if __name__=='__main__':call(*sys.argv[1:])
