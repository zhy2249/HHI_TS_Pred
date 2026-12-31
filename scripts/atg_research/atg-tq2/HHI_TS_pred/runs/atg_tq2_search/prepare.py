from data import *
P1=R.parent/'atg_tq2_dq'
a=(P1/'build_probe.py').read_text()
a=a.replace("b=W/'runs/atg_tq2/restore/HHI/build/vscode-r'","p1=W/'runs/atg_tq2_dq/D1/HHI';b=p1/'build/vscode-r'").replace("S=W/'source/Lib'","S=p1/'source/Lib'")
a=a[:a.index(" assert name=='DepQuant'")]+r''' if name=='TrQuant':
    assert '#include "DQBalance.h"' in s
    return '#include "collect.h"\n'+s.replace('#include "DQBalance.h"','#include "candidate.h"')
 assert name=='DepQuant'
 i=s.index('  else if constexpr (qm > 0)\n  {\n      // TCQ with 4 states')
 j=s.index('      // scalar quantization',i)
 part=s[i:j].replace('      // TCQ with 4 states','''+repr('''    // Physical prices change. Transition and syntax still use the ordinary DQ state.
    auto first=pqData[2];
    if(first.absLevel==1)first.deltaDist+=fold::bias(2,absCoeff);
    if(pqData[2].absLevel==1)pqData[2].deltaDist+=fold::bias(0,absCoeff);
    if(pqData[1].absLevel==1)pqData[1].deltaDist+=fold::bias(1,absCoeff);''')+r''').replace('m_startState.checkRdCostStart(lastOffset, pqData[2], decisions[1]);','m_startState.checkRdCostStart(lastOffset, first, decisions[1]);')
 assert part.count('lastOffset, first,')==2
 s=s[:i]+part+s[j:]
'''+a[a.index(" s=s.replace('  if (firstTestPos"):]
a=a.replace("[('DepQuant','CommonLib')","[('TrQuant','CommonLib'),('DepQuant','CommonLib')").replace("R/'MeasureDQ'","R/'Shadow'")
(R/'build_probe.py').write_text(a)
hdr=(P1/'D1/HHI/source/Lib/CommonLib/DQBalance.h').read_text()
assert hdr.count('!sps.m_tq2D1')==1
(R/'candidate.h').write_text(hdr.replace('!sps.m_tq2D1','(!sps.m_tq2D1 && !fold::d1)'))
s=(P1/'sample.h').read_text().replace('#include "collect.h"','#include "collect.h"\n#include <set>')
s=s.replace('phase,sy,choice,last,nz,dist,bits,lambda,cost','method,sy,choice,last,nz,d0,d1,bits,lambda,cut,hits,changed')
s=s.replace(' auto measure=[&]', ''' int hcnt=0,units=0,entry=0,state0=0;
 for(int j=L;j>=0;j--){
    int u=abs(q[scan[j].idx]);
    if(u==1){units++;hcnt+=state0&1;entry+=(j==L);}
    state0=((state0&1)<<1)^((state0>>1)^(u&1));
 }
 std::set<std::vector<TCoeff>> seen;
 auto measure=[&]''')
s=s.replace('!state&&','mode==0&&')
s=s[:s.index('   int64_t dist=0;')]+'''   int64_t dist[2]={0,0};int delta=0;
   for(int m=0;m<2;m++){
      if(m){d1=true;tr.invTransformNxN(tu,c,rec,qp,false);d1=false;}
      for(int j=0;j<n;j++){
        if(!m&&!choice&&work[j]!=decoded.at(j%w,j/w))abort();
        int e=target[j]-std::clamp(pre[j]+int(work[j]),0,1023);
        dist[m]+=e*e;
      }
   }
   for(int j=0;j<n;j++)delta+=q[j]!=base[j];
   int unique=int(seen.insert(std::vector<TCoeff>(q,q+n)).second);
   fprintf(a.out,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%lld,%lld,%.10f,%.12f,%d,%d,%d\\\\n",
     ordinal,s.m_poc,b.x,b.y,w,h,qp.Qp(false),intra,nos,L,mode,sy,choice,last,pop,(long long)dist[0],(long long)dist[1],bits,lambda,step,unique,delta);
   (void)use;
 };
 mode=0;price(tu,qp,lambda,hcnt,units,entry);restore();measure(s0,0);
 for(mode=0;mode<=5;++mode){
    restore();price(tu,qp,lambda,hcnt,units,entry);solve(tu,CCoeffBuf(src,b),qp,lambda,ctx);
    for(int t=0;t<4;t++){
      auto&l=leaf[t];if(l.last<0)continue;
      restore();std::copy_n(l.q,n,q);tu.lastPos[c]=l.last;measure(t,1);
    }
 }
 mode=0;d1=false;restore();entries.erase(it);
}
}
'''
(R/'sample.h').write_text(s)
