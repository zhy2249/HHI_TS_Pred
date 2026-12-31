from price_rd import *
def make():
    s=(R/'replay.cpp').read_text().replace('#include "engine.h"','#include "compact.h"')
    s=s.replace('Book book;book.load(model,atoi(argv[6]));','Compact<8> book;book.load("headgrid4.bin");')
    s=s.replace('int d=0;if(g>=0)d=book.b[g].score(describe(a,b,sp,p,g));','''int d=0;
       if(g>=0&&g<4){
           auto x=describe(a,b,sp,p,g);x[86]=g;
           if(g==1)x[1]=511-x[1];
           auto local=book;
           local.fresh();
           d=(g==1?-1:1)*local.score(x,g);
       }''').replace('           auto local=book;','           auto &local=books[id];').replace(' vector<int> requests;', ' vector<Compact<8>> books(jobs.size(),book);')
    (R/'head_replay.cpp').write_text(s)
    subprocess.run(['g++','-O3','-march=native','-fopenmp','head_replay.cpp','-o','hrp'],check=True)
def audit():
    file=R/'head8.json'
    s=json.dumps({k:sha(R/k)for k in ['headgrid4.bin','head/0_12.tq','start8.cpp','cut8.py','schema.h','compact.h','maps.h','head_replay.cpp','fastwire.h']},indent=1)
    if file.exists():assert file.read_text()==s
    else:file.write_text(s)
    print(sha(file))
def study():
    self_test()
    for s,t in [(['main'],'dev'),(['history','dev32','unseen32'],'CE32'),(['hold'],'alt3'),(['extra'],'alt32')]:
        matrix(s,'h'+t,[('H8','h8',15,0xd398)])
if __name__=='__main__':
    make();audit()
    subprocess.run([R/'hrp',E,Q,'main,history,dev32,unseen32,hold,extra','h8','.', '0','15'],env=dict(os.environ,OMP_NUM_THREADS='4'),check=True)
    study()
