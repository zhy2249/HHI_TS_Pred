from scale3 import *
def train():
    s=(t/'learn10b.cpp').read_text()
    i=s.index(' auto take5=');j=s.index(' vector<Data>',i)
    s=s[:i]+''' for(unsigned j=0;j<482;j++){
     if(j==12||j==74)continue;
     bool node=(j==309||j==310||(j>=324&&j<=327));
     if(j<106||(group==10&&j<112)||j==148||(j>=152&&j<=155)||(j>=478)||node)
       features.push_back(Feature{j});
 }
''' +s[j:]
    s=s.replace('       verify(a[j][1]', '''       const auto &meta=seq[z-1].fields;
       verify(meta[2]==1,"last node pointer");
       if(meta[5]*meta[6]>=256)continue;
       verify(a[j][1]''')
    s=s.replace('root+"/cheap10"+string(argv[2])','root+"/center14"').replace('{0,2,1,3,4,6,9,10,7,14,15,16,18,19,8,5,11,17}','{0,2,1,3,10}').replace('it<12','it<6')
    (t/'learn14d.cpp').write_text(s)
    compile_it('learn14d')
    subprocess.run([r/'learn14d',r],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
    print([(z.name,len(z.read_text().splitlines()))for z in (r/'center14').glob('*.fit')])
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':train()
