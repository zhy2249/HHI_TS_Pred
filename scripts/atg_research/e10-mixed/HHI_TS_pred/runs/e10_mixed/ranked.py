from dev import *
def collect():
 n=0
 for k,z in cases.items():
    if z['role']=='test'or not z['digest']:continue
    for m in ['old1','old3']:trans(m,'Rank',k,z,True)
    n+=1
 return n
def ready():
 for i in [1,3]:
    loc=R/'tapes'/('old%d_Rank'%i)
    corpus=[]
    for k,z in cases.items():
        if z['role']=='test'or not z['digest']:continue
        p=loc/k
        a=load(p/'ok.json');f=p/'trace.dat'
        assert a['trace']==f.stat().st_size and a['input']==z['digest']
        corpus.append([z['cfg'],z['role'],k,str(f)])
    assert len(corpus)==39
    put(f'm{i}.lst',''.join(' '.join(r)+'\n' for r in corpus))
if __name__=='__main__':
 n=collect()
 if n==39:ready()
 print(n,flush=True)
