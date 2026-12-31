"""Offline U1 decision and result checks. Uses Python 3 and NumPy only."""
from pathlib import Path
import hashlib, csv, sys, statistics, itertools, math
import numpy as np
base=Path(__file__).resolve().parent
def read(name):return list(csv.DictReader((base/'results'/(name+'.csv')).read_text(encoding='utf8').splitlines()))
def h(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def close(a,b):assert math.isclose(float(a),float(b),rel_tol=1.e-9,abs_tol=2.e-6),(a,b)
def digest():
    for line in (base/'SHA256SUMS').read_text().splitlines():
        d,name=line.split('  ',1);assert h(base/name)==d,name
    assert h(base/'TQ4.md')=='97cfa1e09231b6005e2720e32e7d575c60eab6ffc1b871673b22676767684264'
def leaf(code):
    if code==0:return '0'
    if code<7:return '11'+format(code-1,'03b')
    return '11'+format(6+(code>=23),'03b')+format((code-7)%16,'04b')
def solve(M,W,H):
    # M has one row per CTU, not per candidate. No source-dependent ranking is stored in bitstrings.
    rows=np.arange(W*H).reshape(H,W)
    ids=[c for c in range(39)if c!=5]
    def best(cells):
        v=M[cells.ravel()].sum(axis=0)
        score,program=max([(v[j]-len(leaf(j)),leaf(j))for j in ids],key=lambda x:x[0])
        h,w=cells.shape
        if w+h>2:
            p,q=np.split(cells,[max(w,h)//2],axis=1 if w>=h else 0)
            l,t=best(p);r,u=best(q)
            if l+r-2>score+1.e-10:score,program=l+r-2,'10'+t+u
        return score,program
    return best(rows)
def plans(archive):
    for row in read('programmable'):
        case=row['case']
        x=archive[case+'_C']
        ix=x[:,0].astype(int)-1;N=int(row['N'])
        assert np.array_equal(np.unique(ix),np.arange(N))
        result=np.full((N,39),-np.inf)
        a=x[:,1].astype(int)
        low=np.array([0,8,10,14])
        for j in range(39):
            if j<=6:mask=a==[0,8,10,11,12,13,14][j]
            else:
                up=x[:,6]**2>=4*x[:,7]if j<23 else x[:,2]+1>=8
                t=(j-7)%16;mask=a==np.where(up,low[t%4],low[t//4])
            np.maximum.at(result[:,j],ix[mask],x[mask,10])
        diff=result-result[:,0,None]
        assert np.allclose(diff,archive[case+'_H'],atol=1.e-9)
        W,H=(7,4) if 'RaceHorsesC' in case else (10,6)
        xy=archive[case+'_y'].astype(int)
        M=np.zeros((W*H,39))
        np.add.at(M,(xy[:,1]//128)*W+xy[:,0]//128,diff)
        s,bits=solve(M,W,H)
        text=(base/'plans'/case/'tq4-u1.plan').read_text().strip()
        assert text==bits==row['tree'][1:]
        close(len(bits),row['planBits']);close(len(bits)+s,row['g'])
        close((s-24)*100/int(row['total']),row['pure'])
        baseline=archive[case+'_search'].sum();close(baseline,row['search'])
        close((s-24+baseline)*100/int(row['total']),row['combined'])
        sr=list(csv.DictReader((base/'plans'/case/'selection.csv').open()))
        assert len(sr)==N
        for v in sr:close(v['gain'],-float(v['dD'])/float(v['lam'])-float(v['dR']))
        close(sum(float(v['gain'])for v in sr),row['g'])
        print(case,bits,'grid %.5f%%  joint %.5f%%'%(float(row['pure']),float(row['combined'])))
def controls():
    for a in read('local'):
        if a['subset']!='total':continue
        z=list(csv.DictReader((base/'control'/a['case']/'local.csv').open()))
        assert len(z)==int(a['N'])==len(set(t['id']for t in z))
        for t in z:close(t['paired'],-float(t['dD'])/float(t['lam'])-float(t['dR']))
        close(sum(float(t['paired'])for t in z),a['paired'])
        close(100*(float(a['paired'])-int(a['cost']))/int(a['reference']),a['Geq'])
    assert all(q['status']=='incomplete'and q['bd_611_pct']==''for q in read('curves'))
    total=0;T=read('time')
    for row in read('native'):
        k=row['case'];l=row['method']
        a=[q for q in read('frames')if q['case']==k and q['experiment']==l]
        assert len(a)==6
        for role,name in [('Current','cur'),(l,'new')]:
            g=[v for v in a if v['method']==role]
            close(sum(int(v['bits'])for v in g),row[name])
            for c in 'yuv':close(statistics.mean(float(v[c])for v in g),row[name+c])
        close(100*(int(row['new'])/int(row['cur'])-1),row['ratePct'])
        for c in 'yuv':close(float(row['new'+c])-float(row['cur'+c]),row['delta'+c])
        checks=[v for v in read('decoder')if v['case']==k and v['method']==l and v['role'].endswith('-experiment')and v['success']=='True']
        assert len(checks)==2 and all(v['recon']==row['rec']and v['md5']=='3'for v in checks)
        a,b=[statistics.median(float(v['cpu'])for v in T if v['case']==k and v['method']==l and int(v['round'])>=0 and int(v['version'])==i)for i in [0,1]]
        entry,=[q for q in read('timing')if q['case']==k and q['method']==l]
        close(a,entry['base']);close(b,entry['test']);total+=3
    assert total==24
    print('PASS | 4 maps, 8 points, 24 candidate frames, no BD-rate')
if __name__=='__main__':
 digest()
 with np.load(base/'certificate.npz',allow_pickle=False)as d:plans(d)
 controls()
