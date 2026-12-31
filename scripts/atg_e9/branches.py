"""Pointwise matched feature ablations. Refit inter tables on CE only, separate arithmetic states."""
from combine import *
import os,time
def prepare():
    s=(t/'temp.cpp').read_text()
    s=s.replace("const [[maybe_unused]] unsigned period=","[[maybe_unused]] const unsigned period=")
    s=s.replace('vector<Feature> features;',r'''vector<Feature> features;
 const int level=dst.back()-'0';
 auto allow=[&](int k) {
    if(k<0||k>=74)return true;
    if(!level)return false;
    if(k<=1||k==12||k==32||k==36)return true; // centre mean and range, normalised range, reference age
    if(level==1)return false;
    if(k==2||k==3||k==5||(k>=7&&k<=18)||k==33||k==37||k==40||k==43)return true;
    if(level==2)return false;
    if(k<44)return true;
    if(level==3)return false;
    return k<=51||(k>=57&&k<=61);
 };''')
    s=s.replace('if(j==12||j==74)continue;','if(j==12||j==74||!allow(int(j)-235))continue;')
    s=s.replace('root+"/temporal"','root+"/depth"+string(argv[2])')
    (t/'branches.cpp').write_text(s)
    s=(t/'temporal9.cpp').read_text().replace('policy[2][20]','policy[7][20]').replace('constexpr int N=5','constexpr int N=6')
    s=s.replace('{"high","med","lite","base","static"}','{"none","range","spatial","second","depth","full"}')
    s=s.replace('family<2;','family<7;')
    s=s.replace('root+(family?"/temporal/":"/projection/")+to_string(g)', 'root+(family==0?"/projection/":family==6?"/temporal/":"/depth"+to_string(family-1)+"/")+to_string(g)')
    i=s.index('        const auto&features=policy');j=s.index('          cost[g][z]',i)
    s=s[:i]+'''        const bool temporal=a.inter&&g!=12&&g!=13;
        for(int z=0;z<N;z++){
          const auto&features=policy[temporal?z+1:0][g];
          const int count=min(int(features.size()),g==12?0:g==13?2:limit(1,g,true));
          int s=0;
          for(int h=0;h<count;h++){
             auto &u=features[h];
             s+=u.val[u.address(rec,land)];
          }
          const int step=(23*s+(s<0?-32:32))/64;
          const unsigned v2=step?row(m,step):m;
'''+s[j:]
    (t/'depths.cpp').write_text(s)
    for q in ['branches','depths']:
        subprocess.run(['g++','-O3','-std=gnu++17','-fopenmp','-I'+str(w/'scripts/atg_e85'),'-I'+str(w/'source/Lib/CommonLib'),t/(q+'.cpp'),'-o',r/q],check=True)
    subprocess.run(['sync','-f',r],check=True)
def evaluate():
    load()
    labels=['none','range','spatial','second','depth','full']
    tags=['main','classB','history','dev32','unseen32']
    for tag in tags:
        complete=all((r/('omit_'+h)/k/f'{j}.rbsp').is_file()and (r/('omit_'+h)/k/f'{j}.rbsp').stat().st_size>0 for s,k,n,p in inventory()if tag==s for j in range(n)for h in labels)
        if not complete:
            subprocess.run([r/'depths',r,tag,'omit'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
        else:print('retained',tag,flush=True)
        for s,k,n,p in inventory():
            if tag==s:
                for j in range(n):
                    assert (r/'omit_full'/k/f'{j}.rbsp').read_bytes()==(r/'s2_med'/k/f'{j}.rbsp').read_bytes(),(k,j)
        subprocess.run(['sync','-f',r],check=True)
    versions=[('omit_'+s,'omit_'+s,0xe930+i if s!='full'else 0xe916)for i,s in enumerate(labels)]
    price9.rates9(versions,r/'layers',tags)
    parts=[];seqs=[]
    for scope,ss in [('B3',['classB']),('CE3',['main']),('CE32',['history','dev32','unseen32'])]:
        pts={(x['title'],x['name'],int(x['qp'])):x for x in rows(r/'layers/points.csv')if x['scope']in ss}
        for before,after in zip(['E85-M']+['omit_'+j for j in labels],['omit_'+j for j in labels]):
            g=[]
            for title in sorted({v[0]for v in pts}):
                x=curve(pts,title,before,after)
                x['scope']=scope;g.append(x);seqs.append(x)
            parts.append(dict(scope=scope,reference=before,method=after,**{col:st.mean(x[col]for x in g)for col in BD},count=len(g)))
    save(r/'layers/increments.csv',parts);save(r/'layers/sequence_increments.csv',seqs)
    print('layers complete',flush=True)
if __name__=='__main__':
    if not (r/'depths').exists():prepare()
    for i in range(5):
        print(time.asctime(),'family',i,flush=True)
        subprocess.run([r/'branches',r,str(i)],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
        subprocess.run(['sync','-f',r],check=True)
    evaluate()

