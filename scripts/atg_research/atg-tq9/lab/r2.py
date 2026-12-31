from pathlib import Path
p=Path('line.cpp')
s=p.read_text().replace('int trace,int stride){','int trace,int stride,int variant){').replace('auto put=[&](int a,int m){','''int band=(k==len-1)?1:0;
      auto put=[&](int a,int m){''').replace('h,delta);','h,delta+band*65);').replace('int t=tr[4*p+s];const auto& e=best[stride?s:s&1][p];','''const auto& e=best[stride?s:s&1][p];if(e.j==BIG)continue;
          int t=tr[4*p+s];if(variant){
            const bool alt=(variant==1&&band)||(variant==2&&e.mag>=3)||(variant==3&&e.mag==1&&band)||
                (variant==4&&k==1)||(variant==5&&k>0&&k%16==0)||(variant==6&&k==len-2)||
                (variant==7&&e.mag>=2)||(variant==8&&k<=3&&k>0);
            if(alt)t=tr[12+4*p+s];
          }''')
p.write_text(s)
p=Path('run.py')
s=p.read_text().replace('+[ct.c_int]*2','+[ct.c_int]*3').replace("rate='r',trace=False","rate='r',trace=False,launch=None,variant=0,alt=C").replace('tr=H(list(map(int,g if len(g)==12 else g+g[:4])));v=table(par);','''tr=H(list(map(int,(g if len(g)==12 else g+g[:4])+(alt if len(alt)==12 else alt+alt[:4]))));v=np.concatenate([table(par),table(par if launch is None else launch)]);''').replace('if len(rr)>80 else 0)','if len(rr)>80 else 0,variant)').replace('dg=tr[4*np.where(m==0,0,2-m%2)+s]', '''ord=np.arange(len(s));j=ord-(self.e-self.l)[self.u];first=ord==self.e[self.u]
  ch=[np.zeros_like(first),first,m>=3,(m==1)&first,j==1,(j>0)&(j%16==0),ord==self.e[self.u]-1,m>=2,(j<=3)&(j>0)][variant]
  dg=tr[12*ch+4*np.where(m==0,0,2-m%2)+s]''').replace('self.d[self.u],v);dist=', '''self.d[self.u],v[:65]);z[self.e]=center(m[self.e],s[self.e],self.d,v[65:]);dist=''')
p.write_text(s)
