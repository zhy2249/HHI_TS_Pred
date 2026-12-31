import speed
from speed import root
from speedtest import check,titles,stamp,write
import sys,itertools,statistics
specialize = speed.opt
def sparse(s):
    s=specialize(s)
    a=s.index('struct TqEdge {')
    b=s.index('struct TqBank',a)
    s=s[:a]+'''// Each target receives one even, one odd, one zero, one start and one group skip at most.
// Input order within the same destination determines tie handling.
struct TqColumn {
  Decision* base;
  uint8_t n[4];
  int64_t cost[4][5];
  TCoeff level[4][5];
  int8_t src[4][5];
  void add(Decision& dst, int64_t fee, TCoeff m, int from){
    if(fee>=(int64_t(1)<<50)) return;
    const int i=int(&dst-base);
    CHECKD(i<0 || i>3 || n[i]>=5, "TQ18: degree");
    int j=n[i]++;
    cost[i][j]=fee;level[i][j]=m;src[i][j]=from;
  }
};
''' + s[b:]
    s=s.replace('col.n = 0;', 'std::memset(col.n,0,4);')
    a=s.index('          for(int r=0;r<col.n;++r)')
    b=s.index('        low.append',a)
    s=s[:a]+'''          const int k=s&3;
          for(int r=0;r<col.n[k];++r) {
            const auto fee=terminal+(col.cost[k][r]-w.rdCost);
            if(fee>target+12*unit || fee>=pick[1].score || fee>pick[0].score+unit)continue;
            const int source=col.src[k][r];
            const auto level=col.level[k][r];
            if(source==w.prevId && level==w.absLevel)continue;
            Prefix z=source<0 ? Prefix{0,0,0,true} : high[j+1][source];
            z.append(j,level);
            z.mass+=low.mass; z.count+=low.count; z.h^=low.h;
            if(z.mass <= unsigned(j ? trellis[e].absLevel : level))continue;
            offer(z,e,j,source,level,fee);
          }
        }
''' + s[b:]
    s=s.replace('      if(terminal>=inf || terminal-target>12*unit)continue;', '      if(terminal>=inf || terminal-target>12*unit || terminal>pick[0].score+unit)continue;')
    return s
def build():
    speed.opt=sparse
    for m in ['B0','D0']:
        speed.build(m,'G','opt')
def tiny():
    out=[]
    for seq in titles:
        for j in range(3):
            for m,tag in ([('Current',''),('B0',''),('B0','G'),('D0','G'),('D0','')] if j%2==0 else [('D0',''),('D0','G'),('B0','G'),('B0',''),('Current','')]):
                elapsed=check(m,tag,j+31,11,seq)
                out.append(dict(title=seq,mode=m,tag=tag,rep=j,app=elapsed,equal='stream+recon'))
        for m in ['B0','D0']:
            med=lambda m,tag:statistics.median(v['app'] for v in out if v['mode']==m and v['tag']==tag and v['title']==seq)
            print(stamp(),'diagnostic',seq,m,med(m,'G')/med(m,''),med(m,'G')/med('Current',''),flush=True)
        write(root/'tables/fast.csv',out)
if __name__=='__main__':
    if 'build' in sys.argv:build()
    if 'check' in sys.argv:tiny()
