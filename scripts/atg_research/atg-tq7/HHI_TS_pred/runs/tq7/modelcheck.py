"""Numerically verify the two embedded parameter sets using the frozen models (NumPy)."""
import hashlib,re
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent/'frozen'
def nums(s):return np.array([int(x) for x in re.findall(r'-?\d+',s)])
def require(a,b):
 if not np.array_equal(a,b):raise ValueError('model mismatch')
m=np.load(p/'n2.npz');decl=(p/'TQ7Weights.inl').read_text()
for i in range(4):
 w,b=m['arr_'+str(2*i)],m['arr_'+str(2*i+1)]
 if i==0:
    W=np.zeros((64,w.shape[1]));W[np.arange(64)!=52]=w;w=W
 scale=2048 if i<3 else 16384
 require(np.rint(w.T*scale).flatten(),nums(decl.split('W%d['%i)[1].split('=')[1].split(';')[0]))
 require(np.rint(b*scale*(32 if i==0 else 256)).flatten(),nums(decl.split('B%d['%i)[1].split('=')[1].split(';')[0]))
src=(p/'DepQuant.cpp').read_text()
w=nums(src.split('c2Phase[8][8] = {')[1].split('};')[0]).reshape(8,8)
q=np.load(p/'banks.npz')['ISAG_67'].reshape(16,8)
require(q[::2]+[63,31,21,15,12,10,9,7],w)
require(q[1::2],np.zeros((8,8)))
assert 51+(63*51)//1024==54 and 51+(int(w[2,0])*51)//1024==53
print('N1 integer weights, C2 64 cells and the worked example verified.')
