from pathlib import Path as P
import sys,hashlib,csv,subprocess,tempfile,statistics as st
import numpy as np
from itertools import product
t=P(__file__).resolve().parent
def rows(n):return list(csv.DictReader((t/'data'/(n+'.csv')).read_text().splitlines()))
def close(a,b):assert abs(float(a)-float(b))<1e-8,(a,b)
def main():
    for s in (t/'SHA256SUMS').read_text().splitlines():
        h,name=s.split('  ',1);assert hashlib.sha256((t/name).read_bytes()).hexdigest()==h,name
    with tempfile.TemporaryDirectory()as tmp:
        for script in ['audit_theory.py','envelope.py']:
            subprocess.run([sys.executable,t/'math'/script],cwd=tmp,stdout=subprocess.DEVNULL,check=True)
        for name in ['distance.csv','all_rules.csv']:
            assert (P(tmp)/name).read_bytes()==(t/'data'/name).read_bytes()
        if '--lean'in sys.argv:
            proc=subprocess.run(['lean','+leanprover/lean4:v4.36.0',t/'math/Dist.lean'],cwd=tmp,text=True,capture_output=True,check=True)
            assert 'sorryAx'not in proc.stdout and proc.stdout.count('axioms')==6
        if '--cpp'in sys.argv:
            subprocess.run(['g++','-std=c++17','-O2',t/'math/verify_int.cpp','-o',P(tmp)/'check'],check=True)
            subprocess.run([P(tmp)/'check'],check=True)
    act=np.array(list(product(range(4),repeat=4)))
    for p in rows('opportunities'):
        with np.load(t/'data'/(p['case']+'.npz'))as z:C=z['C']
        base=C[:,0,:].min(1);q=(base-C.min((1,2))).sum()
        close(q,p['free_bits']);close(100*q/int(p['bits']),p['free_pct'])
        costs=C[:,act,np.arange(4)].min(2)
        save=(base[:,None]-costs).sum(0)
        assert abs(save[0])<1e-7 and max(save[1:])<0
        close(100*max(save[1:])/int(p['bits']),p['alternative_pct'])
    for row in rows('sse_summary'):
        if row['window']!='all':continue
        v=[x for x in rows('sse_points')if x['split']==row['scope']]
        score=lambda a,b:100*(a/b-1)
        x=[int(u[row['rule']])for u in v];y=[int(u['Current'])for u in v]
        close(st.mean(score(a,b)for a,b in zip(x,y)),row['equal_pct'])
        close(score(sum(x),sum(y)),row['pooled_pct'])
    for row in rows('native'):
        assert row['enc_rec']==row['dec_rec']
        p=[x for x in rows('frames')if x['case']==row['case']]
        for tag,label,prefix in [('Current','reference','ref_'),('D1','actual','')]:
            y=[x for x in p if x['method']==tag]
            assert len(y)==3 and sum(int(x['bits'])for x in y)==int(row[label])
            for ch in 'yuv':close(st.mean(float(x[ch])for x in y),row[prefix+ch])
        close(100*(int(row['actual'])/int(row['reference'])-1),row['rate_pct'])
    print('Verified integrity, finite distances, all 256 mappings per case, SSE and native rate/quality records.')
if __name__=='__main__':main()
