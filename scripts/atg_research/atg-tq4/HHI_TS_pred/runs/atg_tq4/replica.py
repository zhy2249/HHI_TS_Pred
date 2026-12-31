from pitch import *
def pack(n,s):
 s=tiltpatch(n,s)
 if n=='DepQuant':
    a='g_stateTransTab[tu.cs->slice->m_depQuantEnabledIdc]);'
    i=s.index('void DepQuant::dequant(')
    j=s.index(a,i)+len(a)
    s=s[:j]+'''
  if(fold::act&&compID==COMP_Y)tilt::sc.synth(tu,recCoeff.buf,fold::tran);'''+s[j:]
 return s.replace('"tilt_sample.h"','"pack.h"')
def generate_input():
 s=(R/'tilt_sample.h').read_text()
 s=s[:s.index(' auto measure=')]+r''' if(s.m_poc){entries.erase(it);return;}
 static FILE*out=fopen("record.bin","wb");
 const int header[]={ordinal,s.m_poc,b.x,b.y,w,h,qp.Qp(false),L,intra,int(tu.mtsIdx[c]),int(CU::isIBC(*tu.cu))};
 if(!out||fwrite(header,sizeof(header),1,out)!=1)abort();
 for(int i=0;i<n;i++){
   int a0[]={q[i],pre[i],int(decoded.at(i%w,i/w)),target[i]};
   if(fwrite(a0,sizeof(a0),1,out)!=1)abort();
 }
''' +s[s.index(' auto measure='):]
 s=s.replace('auto measure=[&](int sy,int choice)','auto measure=[&](int sy,int choice,int origin,int branch)')
 s=s.replace('   bool use=','   act=true;tran=choice;\n   bool use=')
 s=s.replace('Last impossible','')
 s=s.replace('n0\\n','n0,origin,branch\\n').replace('%d\\n",\n     ordinal','%d,%d,%d\\n",\n     ordinal')
 s=s.replace('int(base[0]));','int(base[0]),origin,branch);')
 s=s[:s.index('   (void)use')]+r'''   if(fwrite(work,sizeof(Pel),n,out)!=size_t(n))abort();
   (void)use;
 };
 restore();measure(s0,-1,-1,-1);
 const bool eligibleP1=lambda<std::exp2((qp.Qp(false)-3.)/3.-4.);
 if(eligibleP1){
    int id=0;
    auto batch=[&](int sy,int origin,int choice){
      for(int m:{0,6,5,8}){
        act=false;
        measure(sy,m,origin,choice);id++;
      }
    };
    batch(s0,-1,-1);
    for(int m:{0,6}){
      tilt::route=m;restore();act=false;
      solve(tu,CCoeffBuf(src,b),qp,lambda,ctx);tilt::route=-1;
      for(int t=0;t<4;t++){
        auto &l=leaf[t];if(l.last<0)continue;
        restore();std::copy_n(l.q,n,q);tu.lastPos[c]=l.last;batch(t,m,t);
      }
    }
    (void)id;
 }
 act=false;restore();entries.erase(it);
}
}
'''
 # Every measured candidate writes one independent residual. Row count is available in costs.csv.
 (R/'pack.h').write_text(s)
def group(k,folder='banks'):
 path=R/folder/k
 counts={}
 for row in read(path/'costs.csv'):
    i=int(row['id']);counts[i]=counts.get(i,0)+1
 assert list(counts)==list(range(1,len(counts)+1)) and max(counts.values())<=37
 (path/'sizes').write_text(''.join(str(n)+'\n'for n in counts.values()))
if __name__=='__main__':
 if 'build'in sys.argv:
    generate_input()
    relink(build,S,'Bank','Decoder',[('DepQuant','Common'),('CABACReader','Decoder'),('DecCu','Decoder')],pack)
 for k in keys:
    wide(k,'Bank','banks');group(k)
