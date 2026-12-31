from dev import *
def collect():
    n=0
    for k,z in cases.items():
        if z['role']!='fit' or not z['digest']:continue
        for m in ['old1','old3']:trans(m,'Unified',k,z,True)
        n+=1
    return n
if __name__=='__main__':
 print(collect(),flush=True)
