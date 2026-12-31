from verifyset import *
import importlib
order=['ref','old0','old1','old2','old3','prod3','prod1','prod2','prod0']
def follow():
 last=time.time()
 while True:
    count=0
    for k,z in cases.items():
        if z['role']!='test':continue
        if not z['digest']:
            if not(z['file'].parent/'done.json').exists():continue
            z['digest']=load(z['file'].parent/'done.json')['hash']
        for name in order:
            q=R/'verify'/name/k/'complete.json'
            if q.exists():
                count+=1;continue
            if name.startswith('prod'):
                if not(R/name/'pass.json').exists():break
                if name!='prod0'and not(R/'pilot/RA'/name/'ok.json').exists():break
            verify(name,k,z)
            count+=1;last=time.time()
    if count==len(order)*16:print('ALL',count,flush=True);return
    if time.time()-last>3600:raise RuntimeError('stalled')
    time.sleep(8)
if __name__=='__main__':follow()
