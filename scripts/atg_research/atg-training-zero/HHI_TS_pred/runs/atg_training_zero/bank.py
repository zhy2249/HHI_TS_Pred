from trees import *
import csv,io,statistics as st,struct,math,re
Y=B/'atg-training/HHI_TS_pred/runs/atg_training'
sys.path.insert(0,str(X))
import cases as old
from collections import Counter,defaultdict
T=H/'source/App/CabacModelTraining'
Z=R/'zero'
def load(f):return json.loads(P(f).read_bytes())
def csvread(f):return list(csv.DictReader(P(f).read_text().splitlines()))
def write(f,rows):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);synced(P(f),s.getvalue())
def catalog():
    data={}
    for k,c in old.cases.items():
        if c['role']=='test' or c['role']=='dev':data[k]=dict(c,part=c['role'])
    for k,c in old.cases.items():
        if c['cfg']=='RA'and c['title']in ['BasketballDrill','PartyScene']:
            data[k]=dict(c,part='A'if 'Basketball'in k else'B')
    for name,ss,grp in [('BQSquare',96,'A'),('BlowingBubbles',256,'B')]:
        for q in old.qps:
            k=f'RA_{name}_s{ss}_n33_q{q}';d=old.TS/k/'reference';item=load(d/'ok.json');p=d/item['attempt']
            sig=item['signature'];h=item['outputs']['stream.bin'];ip=int(next(x for x in sig['flags']if 'IntraPeriod'in x).split('=')[1])
            assert sig['tree']=='6d0082bf83a83b4e286d80cffacb7cd1a6adaa93' and sig['role']=='reference'
            assert [sig[x]for x in ('sequence','start','frames','qp')]==[name,ss,33,q]
            assert sha(p/'encode.log')==item['outputs']['encode.log']
            data[k]=dict(role='fit',cfg='RA',title=name,start=ss,n=33,q=q,file=p/'stream.bin',log=p/'encode.log',digest=h,kind='RA_reference',ip=ip,part=grp)
    paths={l.split()[1]:P(l.split()[3])for l in (A/'files.txt').read_text().splitlines()}
    for r in csvread(A/'cases.csv'):
        t,s,q=r['title'],int(r['start']),int(r['qp'])
        grp={('BasketballDrill',384):'A',('KristenAndSara',448):'A',('PartyScene',320):'B',('FourPeople',96):'B'}.get((t,s))
        if not grp or int(r['frames'])!=32:continue
        k=r['case'];p=paths[k]
        data[k]=dict(role='fit',cfg='LB',title=t,start=s,n=32,q=q,file=p/'input.bin',log=p/'encode.log',digest=r['sha256'],kind='legacy',ip=-1,part=grp)
    assert Counter(x['part']for x in data.values())=={'A':16,'B':16,'dev':4,'test':16}
    assert all(len({x['part']for x in data.values()if x['title']==name})==1 for name in {x['title']for x in data.values()})
    return data
stored=catalog()
def task(m,k):
    return R/'traces'/str(m)/(k+'.cmt')
def capture(pair):
    m,k=pair;z=stored[k];exe=Y/'seed'/str(m)/'CabacModelCollect'
    target=task(m,k);target.parent.mkdir(exist_ok=True,parents=True)
    path=target.with_suffix('.json');log=target.with_suffix('.log')
    if path.exists():
        a=load(path);assert sha(target)==a['hash']and sha(exe)==a['app'];return
    _,md=old.checks(z)
    if target.exists()or P(str(target)+'.part').exists():raise RuntimeError(target)
    with log.open('wb') as f:
        cp=subprocess.run([exe,'-b',z['file'],'-o',target],stdout=f,stderr=f,cwd=target.parent)
    txt=log.read_text(errors='replace')
    assert cp.returncode==0,(target,txt[-450:])
    assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',txt)==md
    meta=re.search(r'CabacModelCollect group=(\d+) substreams=(\d+) bins=(\d+) scored=(\d+) feedback=(\d+)',txt)
    a,b,n,act,fb=map(int,meta.groups())
    assert a==m and b==z['n']
    with target.open('rb')as fh:os.fsync(fh.fileno())
    save(path,dict(key=k,app=sha(exe),input=z['digest'],group=m,subs=b,bins=n,active=act,feedback=fb,hash=sha(target)))
    print(time.ctime(),m,k,n,flush=True)
if __name__=='__main__':
    for k,z in stored.items():
        old.checks(z)
    write(R/'plan.csv',[dict(case=k,part=z['part'],title=z['title'],cfg=z['cfg'],qp=z['q'],start=z['start'],frames=z['n'],ip=z['ip'],input=z['digest']) for k,z in stored.items()])
    order=sorted(stored,key=lambda k:('dev','A','B','test').index(stored[k]['part']))
    for m in range(1,4):
        for variant in ('A','B','AB'):
            sampled=[k for k in order if stored[k]['part']in [*variant,'dev']]
            synced(R/f'{variant}{m}.tsv',''.join(('valid' if stored[k]['part']=='dev'else'train')+'\t'+k+'\t1\t'+str(task(m,k).relative_to(R))+'\n'for k in sampled))
        synced(R/f'held{m}.tsv',''.join('test\t'+k+'\t1\t'+str(task(m,k).relative_to(R))+'\n'for k in order if stored[k]['part']=='test'))
    with cf.ThreadPoolExecutor(3)as pool:list(pool.map(capture,[(m,k)for k in order for m in (1,2,3)]))
