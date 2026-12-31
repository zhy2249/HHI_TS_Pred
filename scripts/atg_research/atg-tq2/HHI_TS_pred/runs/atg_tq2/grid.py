from common import *
from price_rd import *
def build_grid():
    s=(R/'replay.cpp').read_text().replace('#include "engine.h"','#include "grid.h"')
    s=s.replace('Book book;book.load(model,atoi(argv[6]));','''vector<Grid> grid(masks.size());
 for(size_t j=0;j<masks.size();j++)grid[j].loadfile(model+"/"+(masks[j]%2?"plain":"grid")+(masks[j]<3?"4":"16")+".bin");''')
    s=s.replace('int d=0;if(g>=0)d=book.b[g].score(describe(a,b,sp,p,g));','''int d=0;
       Feature x{};
       if(g>=0){x=describe(a,b,sp,p,g);x[86]=g;if(g==1)x[1]=511-x[1];}''')
    s=s.replace('int truth,group,score;','int truth,group,score;array<int,4> bids{};')
    s=s.replace('bool hit=g>=0&&((masks[k]>>g)&1);','bool hit=g>=0;d=hit?(g==1?-1:1)*grid[k].score(x):0;check.back().bids[k]=d;')
    s=s.replace('int d=(a.group>=0&&(masks[k]>>a.group&1))?a.score:0;','int d=a.bids[k];')
    (R/'grid_replay.cpp').write_text(s)
    subprocess.run(['g++','-std=c++17','-O3','-march=native','-fopenmp','grid_replay.cpp','-o','grp'],check=True)
def execute():
    plan=dict(grid4=0xd391,plain4=0xd392,grid16=0xd393,plain16=0xd394)
    freeze={p:sha(R/p) for p in ['u32.json','schema.h','grid.h','maps.h','lattice.py','grid_replay.cpp']+[k+'.bin' for k in plan.keys()]}
    path=R/'grid.json'
    if path.exists():assert jsonfile(path)==freeze
    else:path.write_text(json.dumps(freeze,indent=2))
    subprocess.run([R/'grp',E,Q,'history,dev32,unseen32,hold,extra','lattice','.', '0','0','1','4','5'],env=dict(os.environ,OMP_NUM_THREADS='4'),check=True)
    for scope,t in [(['history','dev32','unseen32'],'CE32'),(['hold'],'alt3'),(['extra'],'alt32')]:
        matrix(scope,'g'+t,[(name,'lattice',m,plan[name]) for name,m in zip(plan,[0,1,4,5])])
if __name__=='__main__':build_grid();execute()
