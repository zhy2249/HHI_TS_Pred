from pathlib import Path as P
import hashlib,sys,csv,subprocess,tempfile,statistics as st,io,json
import numpy as np
root=P(__file__).resolve().parent
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(k):return list(csv.DictReader((root/'tables'/(k+'.csv')).read_text().splitlines()))
def check(x,y):assert abs(float(x)-float(y))<2e-7,(x,y)
def main():
    for h,n in [a.split('  ',1)for a in (root/'SHA256SUMS').read_text().splitlines()]:
        assert digest(root/n)==h,n
    with tempfile.TemporaryDirectory() as tmp:
        if '--cpp'in sys.argv:
            for src,match in [('small','4687440'),('check','38325')]:
                exe=P(tmp)/src
                subprocess.run(['g++','-std=c++17','-O3',root/'math'/(src+'.cpp'),'-o',exe],check=True)
                s=subprocess.check_output([exe],text=True);assert match in s
                print(s.strip())
        if '--lean'in sys.argv:
            r=subprocess.run(['lean','+leanprover/lean4:v4.36.0',root/'math/Search.lean'],cwd=tmp,check=True,capture_output=True,text=True)
            assert r.stdout.count('axioms')==8 and 'sorryAx'not in r.stdout
            print('Lean checks',r.stdout.count('axioms'))
        sys.path.insert(0,str(root/'analysis'))
        from verified import geometry,numerical
        for x,y in zip(geometry(),read('mask')):
            assert x['possible_mask']==int(y['possible_mask'])
        p=numerical()
        assert len(p)==160 and sum(x[-1]>1.e-8 for x in p)==145
    for t in read('exact'):
        z=np.genfromtxt(root/'brief'/t['case']/'exact.csv',delimiter=',',names=True,dtype=np.int64)
        assert int(t['n'])==len(z)
        assert (z['exact']<=z['post']).all()
        check(t['old_loss'],np.sum((z['post']-z['exact'])/z['price']))
        check(t['three'],np.sum((z['post']-z['heur2'])/z['price']))
        check(t['n_strict'],(z['post']>z['exact']).sum())
    print('short trellis',sum(int(x['n'])for x in read('exact')))
    for k in {x['case']for x in read('shadow')}:
        data=(root/'brief'/k/'costs.csv').read_bytes().replace(b'\\n',b'\n')
        a=np.loadtxt(io.BytesIO(data),delimiter=',',skiprows=1).reshape(-1,25,22)
        assert (a[:,1:,10]==np.arange(24)//4).all()
        c=a[:,:,16]/a[:,:,18]+a[:,:,17]
        c0=a[:,:,15]/a[:,:,18]+a[:,:,17]
        keep=[0]+[4*m+j for m in (0,2,3,4)for j in range(1,5)]
        z=next(t for t in read('shadow')if t['case']==k and t['model']=='three')
        g=c[:,:5].min(1)-c[:,keep].min(1)
        check(g.sum(),z['actual_gain']);check((g>1e-6).sum(),z['new_wins'])
        check((c0[:,:5].min(1)-c0[:,keep].min(1)).sum(),z['curr_gain'])
    print('HHI candidate comparisons checked')
    for r in read('effects'):
        if r['part']!='all':continue
        a=np.loadtxt(root/'brief'/r['case']/'sse.csv',delimiter=',',skiprows=1,dtype=np.int64)
        assert len(a)==int(r['n'])
        for j,k in enumerate(['base','raw','flat','incoming','full','level','phase','both']):
            assert int(a[:,11+j].sum())==int(r[k])
    for v in read('gains'):
        a=[x for x in read('effects')if x['part']==v['part'] and v['scope']in('all',x['scope'])]
        d=np.array([[int(q['base']),int(q[v['mode']])]for q in a])
        check(v['mean'],100*((d[:,1]/d[:,0]).mean()-1))
        check(v['pool'],100*(d[:,1].sum()/d[:,0].sum()-1))
        check(v['wins'],(d[:,1]<d[:,0]).sum())
    print('integer reconstruction 18 points verified')
    for t in read('native'):
        assert t['enc_rec']==t['dec_rec']
        a=[v for v in read('frames')if v['case']==t['case']]
        for m,k,s in [('Current','reference','ref_'),('Z1','actual','')]:
            v=[q for q in a if q['method']==m]
            assert len(v)==3 and sum(int(q['bits'])for q in v)==int(t[k])
            for key in 'yuv':check(st.mean(float(q[key])for q in v),t[s+key])
        check(t['rate_pct'],100*(int(t['actual'])/int(t['reference'])-1))
    print('native frame tables and recorded reconstruction digests checked')
if __name__=='__main__':main()
