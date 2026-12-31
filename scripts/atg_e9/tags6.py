from scale3 import *
import numpy as np
train=['fit','transfer']
screen=['main','classB','history','dev32']
def audit(scopes):
    ref=r/'land6/probe/LandApp';identity=sha(ref)
    stats=[]
    for sc,k,n,p in inventory():
        if sc not in scopes:continue
        d=r/'land6'/k;meta=json.loads((d/'status.json').read_text())
        assert meta['binary']==identity and meta['nodes']==sha(d/'nodes.bin')and meta['source']==sha(p/'input.bin')
        a=np.fromfile(d/'nodes.bin','<u2').reshape(-1,128)
        b=np.fromfile(r/'land2'/k/'nodes.bin','<u2').reshape(-1,128)
        assert np.array_equal(a[:,:90],b[:,:90])
        x=a[:,16:];inter=(a[:,0]>1)&(a[:,14]==0)
        assert not np.any(x[~inter,74:]) and np.all(x[:,88]<=5)
        hit=x[:,88]>0
        assert np.all(x[hit,76]<=x[hit,77])and np.all(x[:,89]<16)
        stats.append(dict(scope=sc,case=k,n=n,nodes=len(x),interY=int(inter.sum()),history=int(hit.sum()),centres=int((x[:,74]>0).sum()),mixed_size=int((x[:,78]>0).sum()),all_skip=int((x[:,94]==5).sum()),sha256=meta['nodes']))
    save(r/('compare6_'+scopes[0]+'.csv'),stats)
    print('audit',len(stats),{k:sum(z[k]for z in stats) for k in ['n','nodes','interY','history','centres','mixed_size','all_skip']},flush=True)
def build():
    s=(t/'learn5.cpp').read_text().replace('/land5/','/land6/').replace('root+"/motion"','root+"/tagged"').replace('?112:90','?106:89')
    assert '/tagged'in s and '?106:89'in s
    (t/'learn6.cpp').write_text(s)
    compile_it('learn6')
    s=(t/'motion5.cpp').read_text().replace('/land5/','/land6/').replace('/motionA/','/taggedA/').replace('/motionB/','/taggedB/')
    s=s.replace('"dc','"area').replace('"warp','"leaf')
    assert '"leaf_rich"'in s and 'arithmetic control'in s
    (t/'leaf6.cpp').write_text(s)
    compile_it('leaf6')
def learn():
    for v in 'AB':
        subprocess.run([r/'learn6',r,v],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
        subprocess.run(['sync','-f',r],check=True)
def test(tags):
    load()
    subprocess.run([r/'leaf6',r,','.join(tags),'tree'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plan=[('s3_synth','tree_s3',0xe918),('s3_rich','tree_rich',0xe919)]+[('tree_'+h,'tree_'+h,0xe970+i)for i,h in enumerate(['area','leaf','area_rich','leaf_rich'])]
    price9.rates9(plan,r/('label_'+tags[0]),tags,False,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    audit(train)
    build()
    learn()
    audit(screen)
    test(screen)
