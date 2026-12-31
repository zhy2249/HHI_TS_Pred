"""Verify TQ8 offline. No native application, subprocess or source pictures."""
import os,sys,hashlib,re
from pathlib import Path
p=Path(__file__).resolve().parent
os.environ['T8']=str(p)
os.environ['OMP_NUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']='1'
sys.dont_write_bytecode=True
sys.path.insert(0,str(p/'lab'))
from records import *
from phase8 import evaluate
from audit import backtrack,brute
from robust import check
from shared import rules,exact
from test_geometry import audit
def close(x,y):
 assert abs(float(x)-float(y))<2e-7,(x,y)
def verify():
 if not __debug__:raise ValueError('Python assertions must stay on')
 if (p/'SHA256SUMS').exists():
    for t in (p/'SHA256SUMS').read_text().splitlines():
        s,n=t.split('  ',1);assert sha(p/n)==s,n
 s=(p/'proofs.log').read_text();assert not re.search('sorryAx|error:|warning:',s)
 n=sum(len(re.findall(r'^theorem ',(p/'lab'/name).read_text(),re.M))for name in ['TQ8.lean','Shape.lean'])
 assert n==41 and s.count("'TQ8")==n
 print('Lean transcript',n,'statements. Use bash proofs.sh for a fresh check.')
 audit();brute();check()
 pts=read(Z/'points.csv');qs=read(Z/'inputs_q.csv');assert len(pts)==32 and len(qs)==6
 assert sum(int(r['tu'])for r in qs)==22776
 for a in pts:
    close(a['gain_eq_bits'],int(a['whole_bits'])*float(a['percent'])/100)
    close(a['net24'],float(a['percent'])-2400/int(a['whole_bits']))
    for x,y in [('first','later'),('positive','negative')]:close(a['percent'],float(a[x])+float(a[y]))
 z=np.load(p/'evidence.npz',allow_pickle=False)
 for i,t in enumerate(qs):
    k=t['case'];b=int(t['totalBits']);a=tuple(z['s%d_%d'%(i,j)]for j in range(10))
    assert pts[i]['case']==k
    for K,tag in [(2,'pair'),(2,'g0_8'),(4,'quad')]:
        raw,fix,cost,flips,act,caps,num=backtrack(a,K,tag)
        y,=[r for r in read(Z/'decomposition.csv')if r['k']==k and r['label']==tag]
        close(y['fixed'],fix.sum()*100/b);close(y['gross'],raw[:,1].sum()*100/b)
        close(y['without_new'],raw[:,2].sum()*100/b);close(y['recovered'],(raw[:,1]-fix).sum()*100/b)
        if tag=='pair':close(pts[i]['percent'],y['gross'])
        for j,r in enumerate([q for q in read(Z/'admission.csv')if q['k']==k and q['label']==tag]):
            close(caps[j],r['threshold']);close(cost[:,2+j].sum()/cost[:,1].sum(),r['share']);close(raw[:,2+j].sum()*100/b,r['rate'])
    name='grid'if i<4 else'twin'
    for view in (['KL','span','energy','K']if i<4 else ['T','HL','H','TS']):
        A=z['B%d'%i+view];w=z['w'+str(i)]
        rule,=[r for r in read(Z/(name+'_rules.csv'))if r['case']==k and r['view']==view]
        F=rules(A.shape[1],A.shape[2])
        sc,_=exact(A,w,F)
        close(sc.max()*100/b,rule['self'])
        v=np.array([int(x)for x in rule['rule'][1:]])
        close((A[:,np.arange(len(v)),v].max(1)@w)*100/b,rule['test_gain'])
    print('short',k,round(float(pts[i]['percent']),6))
 if '--short'not in sys.argv:
    d=np.load(p/'cosine.npz',allow_pickle=False);table=read(Z/'long_envelope.csv')
    for i,t in enumerate(pts[6:]):
        a=tuple(d['t%d_%d'%(i,j)]for j in range(10))
        for K,ns in [(2,['base','pair','g0_6','g0_8','g8_8','g0_-8']),(4,['base','quad','g0_8'])]:
            v,n=evaluate(a,K,ns)
            for j0,name in enumerate(ns):
                r,=[b for b in table if b['k']==t['case']and int(b['K'])==K and b['label']==name]
                close(int(r['groups']),n);close(r['eff'],100*v[:,j0].sum()/int(t['whole_bits']))
                if name=='pair':close(t['percent'],r['eff'])
    print('long: all 26 projections, 234 entries verified')
 for r in read(Z/'summary.csv'):
    if r['label']!='pair':continue
    z0={'short main':pts[:4],'short transfer':pts[4:6],'all short':pts[:6],'long LB':[t for t in pts[6:]if t['cfg']=='LB'],'long RA':[t for t in pts[6:]if t['cfg']=='RA'],'held LB':pts[-9:-1],'held RA':pts[-1:]}[r['scope']]
    close(np.mean([float(y['net24'])for y in z0]),r['flag']);close(np.mean([float(y['percent'])for y in z0]),r['eff'])
    print(r['scope'],round(float(r['eff']),6),round(float(r['flag']),6))
 print('TQ8: PASS')
if __name__=='__main__':verify()
