"""Conditioning on measured reference disagreement and inter-picture displacement."""
from scale3 import *
import numpy as np
train=['fit','transfer'];screen=['main','classB','history','dev32']
def audit(scopes):
    stats=[];apps=r/'land5/probe/LandApp'
    md5=sha(apps)
    for sc,k,n,p in inventory():
        if sc not in scopes:continue
        path=r/'land5'/k
        receipt=json.loads((path/'status.json').read_text())
        assert receipt['source']==sha(p/'input.bin') and receipt['binary']==md5 and receipt['nodes']==sha(path/'nodes.bin')
        a=np.fromfile(path/'nodes.bin',dtype='<u2').reshape(-1,128)
        b=np.fromfile(r/'land2'/k/'nodes.bin',dtype='<u2').reshape(-1,128)
        assert a.shape==b.shape and np.array_equal(a[:,:90],b[:,:90]),k
        x=a[:,16:]
        assert np.all(x[:,75]<=x[:,6]) and np.all(x[:,96]<=x[:,90])
        v=x[:,108]>0
        if n>2:assert v.any(),k
        stats.append(dict(scope=sc,case=k,frames=n,nodes=len(x),eligible=int(v.sum()),moving=int((x[:,100]>0).sum()),local_better=int((v&(x[:,90]<x[:,6])).sum()),local_worse=int((v&(x[:,90]>x[:,6])).sum()),pair_smaller=int((v&(x[:,92]<x[:,6])).sum()),sha256=receipt['nodes']))
    save(r/('compare5_'+scopes[0]+'.csv'),stats)
    print('checked',len(stats),{v:sum(z[v]for z in stats)for v in ['frames','nodes','eligible','moving','local_better','local_worse','pair_smaller']},flush=True)
def generate5():
    s=(t/'learn3.cpp').read_text().replace('dst=root+"/scale"', 'dst=root+"/motion"')
    s=s.replace("const bool enhance=dst.back()=='B';","const bool enhance=true; unsigned end=dst.back()=='B'?112:90;")
    s=s.replace("j<235+74","j<235+end").replace('f.id<309','f.id<347')
    s=s.replace('root+"/land2/"+v.key+"/nodes.bin"','root+"/land5/"+v.key+"/nodes.bin"')
    assert 'j<235+end'in s and 'f.id<347'in s and 'take<NodeData>(root+"/land5/'in s
    (t/'learn5.cpp').write_text(s)
    compile_it('learn5')
    s=(t/'mix3.cpp').read_text().replace('root+"/land2/"','root+"/land5/"').replace('q.f+74','q.f+112')
    s=s.replace('policy[3][20]','policy[4][20]').replace('family<3;','family<4;')
    s=s.replace('family==2?"/scaleB/":family?"/scaleA/":"/projection/"','family==1?"/scaleB/":family==2?"/motionA/":family==3?"/motionB/":"/projection/"')
    s=s.replace('{"nod", "rel", "plain", "synth", "rich", "upper"}','{"s3", "dc", "warp", "rich", "dc_rich", "warp_rich"}')
    i=s.index('          bool skip=');j=s.index('          int s=0;',i)
    s=s[:i]+'''          const bool skip=true;
          const auto&features=policy[temporal?1+(z%3):0][g];
          int cap=g==12||g==13?0:!a.inter?limit(1,g,true):z>=3?12:sparse[g];
'''+s[j:]
    s=s.replace('for(int z=0;z<N;z++){finish(out[z],f.events);store(','''for(int z=0;z<N;z++){finish(out[z],f.events);
         if(z==0||z==3)verify(out[z].buf==take<uint8_t>(root+(z==0?"/s3_synth/":"/s3_rich/")+v.key+"/"+to_string(i)+".rbsp"),"arithmetic control");
         store(''')
    assert 'q.f+112' in s and 'arithmetic control'in s and 'motionB' in s
    (t/'motion5.cpp').write_text(s)
    compile_it('motion5')
def training():
    for area in ['A','B']:
        subprocess.run([r/'learn5',r,area],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
        subprocess.run(['sync','-f',r],check=True)
def evaluate(tags):
    load()
    subprocess.run([r/'motion5',r,','.join(tags),'reg'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plan=[('s3_synth','reg_s3',0xe918),('s3_rich','reg_rich',0xe919)]+[('reg_'+h,'reg_'+h,0xe960+i)for i,h in enumerate(['dc','warp','dc_rich','warp_rich'])]
    price9.rates9(plan,r/('registration_'+tags[0]),tags,False,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    audit(train)
    generate5()
    training()
    audit(screen)
    evaluate(screen)
