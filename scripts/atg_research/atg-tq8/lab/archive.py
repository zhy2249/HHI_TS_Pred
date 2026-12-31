"""Reduce the locally held source records to compact numeric certificates."""
from shared import *
from envelope import sample
def archive():
 d={}
 for i,k in enumerate(main()):
    a=sample(k)
    for j,q in enumerate(a):
        if j in [0,1]:q=q.astype('i4')
        d['s%d_%d'%(i,j)]=q
    if i<4: name='grid';sel=['KL','span','energy','K'];p=old4(k)
    else:name='twin';sel=['T','HL','H','TS'];p=transitions(k)
    d['w'+str(i)]=p[2]
    for t in sel:d['B'+str(i)+t]=fold(p,t,int(p[3][t].max())+1)
 np.savez_compressed(out/'evidence.npz',**d)
 print('bytes', (out/'evidence.npz').stat().st_size)
if __name__=='__main__':archive()
