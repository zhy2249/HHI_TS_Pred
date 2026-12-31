from base import *
v=(lab/'fibers.cpp').read_text()
def patch(a,b):
 global v
 assert a in v,a
 v=v.replace(a,b)
patch('int key=0;double values','int key=0,bit=-1;double beta=0;double values')
patch('m*r.values[prior.loc[a]]','m*(r.values[prior.loc[a]]+((r.bit>=0&&(a>>r.bit&1))?r.beta:0))')
patch('int f=pool[item[k].key].supp;', 'int f=pool[item[k].key].supp;if(item[k].bit>=0)f|=1<<item[k].bit;')
p=v.index('   if(score>top+1.e-8)')
end=v.index('\n  };',p)
v=v[:p]+r'''   auto keep=[&](double ss,int z,double coef,const double*hw){
    if(ss>top+1.e-8){
     top=ss;best.key=id;best.bit=z;best.beta=coef;
     for(int i=0;i<K;i++){best.values[i]=(S[i]-(z<0?0:coef*hw[i]))/H[i];best.mass[i]=H[i];}
    }
   };
   keep(score,-1,0,nullptr);
   if(o.rule0>=4){
    for(int k=0;k<6;k++)if(!(q.supp>>k&1)||q.kind){
     if(lock&&k!=r.bit)continue;
     double hw[64]{},L=0,X=0;
     for(int u=0;u<64;u++)if(u>>k&1){hw[q.loc[u]]+=B[u];L+=A[u];X+=B[u];}
     for(int i=0;i<K;i++){double p=hw[i]/H[i];L-=S[i]*p;X-=hw[i]*p;}
     if(X<1.e-7)continue;
     double extra=(q.supp>>k&1?0:import[k])+.48*use+o.storage*2/cap0[g];
     double bb=clamp(round(L/X),-127.,127.);
     if(bb!=0.)keep(score+bb*(2*L-bb*X)-mult*extra,k,bb,hw);
    }
   }''' +v[end:]
patch('old.m[s.task[i]]*r.values[next.loc[a]]','old.m[s.task[i]]*(r.values[next.loc[a]]+((r.bit>=0&&(a>>r.bit&1))?r.beta:0))')
patch("out<<g<<' '<<j<<' '<<r.key;", "out<<g<<' '<<j<<' '<<r.key<<' '<<r.bit<<' '<<r.beta;")
patch('ofstream o("tables/spaces.csv")','ofstream o("work/checkspace.csv")')
(lab/'affine.cpp').write_text(v)

