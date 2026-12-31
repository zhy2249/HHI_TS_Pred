from dev import *
def setup(m,strict=False):
 d=R/'tapes'/('old%d_Unified'%m)
 samples=[]
 for k,z in cases.items():
    if z['role']=='test':continue
    p=d/k
    if not(p/'ok.json').exists():
        if strict:raise ValueError(k)
        continue
    a=load(p/'ok.json')
    assert a['trace']==(p/'trace.dat').stat().st_size and a['input']==z['digest']
    samples.append([z['cfg'],z['role'],k,str(p/'trace.dat')])
 put(f"initial{m}.lst",''.join(' '.join(r)+'\n' for r in samples))
 print(m,len(samples))
if __name__=='__main__':
 for i in (1,3):setup(i,'strict'in sys.argv)
