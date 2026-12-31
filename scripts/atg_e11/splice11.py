from common11 import *
from probe11 import initial
def transform():
    initial()
    path=W/'source/Lib/CommonLib/DepQuant.cpp'
    s=path.read_text().replace('#include "CommonLib/E11Probe.h"','#include "CommonLib/E11Splice.h"')
    k='  int     prevId;\n};'
    assert s.count(k)==1
    s=s.replace(k,'''  int     prevId;
  int64_t otherCost=std::numeric_limits<int64_t>::max()>>2;
  TCoeff otherLevel=0;
  int otherId=-2;
  inline void consider(int64_t cost,TCoeff level,int id){
    if(cost<rdCost){
      otherCost=rdCost;otherLevel=absLevel;otherId=prevId;
      rdCost=cost;absLevel=level;prevId=id;
    }else if(cost<otherCost){
      otherCost=cost;otherLevel=level;otherId=id;
    }
  }
};''')
    s=s.replace('int64_t        rdCostZ   = m_rdCost;', 'int64_t        rdCostZ   = m_rdCost;\n    bool feasibleZ=true;')
    assert s.count('bool feasibleZ=true;')==2
    s=s.replace('rdCostZ = decisionA.rdCost;', 'feasibleZ=false;').replace('rdCostZ = decisionZ.rdCost;', 'feasibleZ=false;')
    def sub(m):
        cost,d,level,idx=m.groups()
        return '    '+('if(feasibleZ)'if cost=='rdCostZ'else'')+d+'.consider('+cost+','+level+','+idx+');'
    s,steps=re.subn(r'    if \((rdCost[A-Z]?) < (decision[A-Z]?)\.rdCost\)\n    \{\n      \2\.rdCost\s+= \1;\n      \2\.absLevel\s*= ([^;]+);\n      \2\.prevId\s+= ([^;]+);\n    \}',sub,s)
    assert steps==7,steps
    s=s.replace('E11Lab::opportunities(tu,compID,tCoeff,tuPars.m_scanId2BlkPos,m_trellis,s,scanIdx-1);','E11Lab::sidetracks(tu,compID,tCoeff,tuPars.m_scanId2BlkPos,m_trellis,s,scanIdx-1,qCoeff);')
    write(path,s);sync()
def build():
    target=R/'splice';target.mkdir(exist_ok=True)
    if (target/'sha.json').is_file():return
    transform()
    with (R/'splice-build.log').open('w')as log:subprocess.run(['make','-j'],cwd=W,env=dict(clean(),HHI_JOBS='4'),stdout=log,stderr=log,check=True)
    for p in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:shutil.copy2(W/'bin/release'/p,target/p)
    write(target/'sha.json',json.dumps({f.name:sha(f)for f in target.glob('*App')}));sync()
if __name__=='__main__':
    build()
    import match11
    match11.run()

