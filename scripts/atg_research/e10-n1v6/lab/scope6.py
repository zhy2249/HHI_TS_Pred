from env6 import *
letters='SFRTH';switches=[1,2,4,8,16];picks=[31,19,23,27]
pairs=[4,23,31];strict=[1,2,4,8,16,30,29,27,23,15,19]
def mask(i):
 if i==0 or i==32:return 0
 if i<=31:return i
 if 33<=i<=38:return pairs[(i-33)%3]
 if 101<=i<=131:return i-100
 raise ValueError(i)
def width(i):return (4 if 33<=i<=35 else 2 if 36<=i<=38 else 8)if mask(i)&4 else 0
def sym(m):return ''.join(k for k,v in zip(letters,switches)if m&v) or 'B'
def num(m):return m or 32
def name(i):
 if i<=0:return {0:'Current',-1:'V5-38P',-2:'Off',-3:'M1'}[i]
 return ('I-' if i>=100 else'')+sym(mask(i))+('_'+str(width(i))if mask(i)&4 else '')
def fieldmask(q):
 j=int(q['field']);g=q['group']
 if j in (9,10,14,52,53,84):return 2
 return dict(B=0,S=1,P=1,F=2,R=4,M=8,V=8,G=8,X=8,A=16,H=16)[g]
def enabled(i,q):
 j=int(q['field']);m=mask(i);k=fieldmask(q)
 if k and not m&k:return False
 if k==4 and width(i)<8 and j>=265:return False
 return True
fields=read('fields');D=len(fields)+1;assert D==254
def version(i):return 0xbc00+i if i>0 else 0
def bankname(i,g):return models/f'b{i}_{g}.json'
def banks(i):return [rd(bankname(i,g))for g in (0,1)]
def layout(i):return 'base' if i<33 else'short' if i<=38 else'isolated'
def key(i,g):
 if i>=100:return f'i{i}_{g}'
 return ('two'if width(i)==2 else'clip')+str(g)
def rawname(k):return v5/'traces'/k/'n1v5.dat'
def backup(k):return v5/'hold'/k/'n1v5.dat'
def trace(k):return rawname(k) if k in bvi or k in cat else backup(k)
def reuse(dst,f):
 if dst.exists():assert sha(dst)==sha(f),(dst,f)
 else:os.link(f,dst)
def selected():return [i for i in range(1,39)]+[100+m for m in strict]
def frozen(i):return (meta/f'arm{i}.json')

