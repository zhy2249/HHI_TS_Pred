from launch7 import *
from off7 import C0
from lattice7 import coefficients
import collections
def check():
 rows=[]
 for k in eval7:
    a=np.load(cd(k)/'slopes.npy');u=coefficients(k,['ISAG_67'],dict(np.load('banks.npz')))[:,0]
    t=(a[:,19]==0)&(a[:,2]<=8)
    assert not np.any((~t)&(u!=0))
    cell=(a[:,3]>>1)+2*(a[:,1]<3)+4*(a[:,7]==1)
    rows.append(dict(key=k,nonzero=len(a),admitted=t.sum(),altered=int(np.count_nonzero(u)),mean_abs=float(np.mean(abs(u))),maximum=int(np.max(abs(u))),affected_tu=len(np.unique(a[u!=0,22])),**{'cell'+str(j):np.count_nonzero(t&(cell==j))for j in range(8)}))
 write('coverage.csv',rows);print({n:sum(int(q[n])for q in rows[:8])for n in ['nonzero','admitted','altered','affected_tu']},flush=True)
def start():
 lines=csvread('allprograms.csv')
 for exe in ['EncoderApp','DecoderApp','DecoderAnalyserApp','CabacTraining']:
    p=C0/'bin/release'/exe
    a=subprocess.check_output(['size',str(p)]).decode().splitlines()[1].split()
    lines.append(dict(mode='C2off',executable=exe,bytes=p.stat().st_size,text=a[0],data=a[1],bss=a[2],sha=sha(p),macros=sha(C0/'source/Lib/CommonLib/TypeDef.h')))
 write('binary.csv',lines)
 for tag,prog in [('N1',app),('C2',L2),('off',ctrl),('C2off',C0),('Current',e_base)]:
    for r in lines:
        if r['mode']==tag:assert sha(prog/'bin/release'/r['executable'])==r['sha']
 n=0
 for k in learn+dev7+eval7:
    a=rawinfo(k);r=load(cd(k)/'start.json');assert a['reference']==r['reference']and r['hash']==sha(cd(k)/'tu.bin')
    n+=a['n']
 print('verified logs',n)
def naldetail(tag,scope):
 rows=[]
 for k in feedback4.cases():
    m=feedback4.info(k);paths=[('Current',m['stream']),('C2',H/k/'C2/loop.bin')] if scope=='long'else [('Current'if z=='ref'else z,f/'center'/k/z/'loop.bin')for z in ['ref','C2','N1']]
    for mode,path in paths:
        bits=old.count(path.read_bytes())
        data=collections.Counter()
        for pre,u in old.nal(path.read_bytes()):
            x=old.typ(u)
            a='vcl' if x&8 else 'sps'if x==17 else 'pps' if x==0 else 'aps'if x in (2,3)else 'sei'if x in (5,6)else 'rest'
            data[a]+=8*(len(pre)+len(u))
        keys=['vcl','sps','pps','aps','rest','sei'];assert sum(data[z]for z in keys[:-1])==bits
        if mode=='Current':base=data.copy()
        rows.append(dict(key=k,mode=mode,bits=bits,**{z:data[z]for z in keys},**{'d'+z:data[z]-base[z]for z in keys}))
 write(tag+'_nal.csv',rows)
if __name__=='__main__':
 if 'full'in sys.argv:naldetail('fullres','long')
 else:check();start();naldetail('pilot','short')
