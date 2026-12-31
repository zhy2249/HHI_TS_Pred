from base import *
def swap(a,b):
 global src
 assert src.count(a)==1,a
 src=src.replace(a,b)
src=(lab/'choose.cpp').read_text()
swap('struct Cut{','std::ofstream flagout;\nstruct Cut{\n bool linear=false;')
swap('  double top=-1e100;',r'''
  double G[7][7]{},b0[7]{};
  for(int a=0;a<64;a++){
   double x[7]{1};
   for(int i=0;i<6;i++)x[i+1]=a>>i&1;
   for(int i=0;i<7;i++){
    b0[i]+=x[i]*sum[a];
    for(int j=0;j<7;j++)G[i][j]+=x[i]*x[j]*h[a];
   }
  }
  double top=-1e100;''')
swap('   if(v>top){top=v;best=c;}',r'''   if((!lock||!r.linear)&&v>top){top=v;best=c;}
   if(d&&(!lock||r.linear)){
    int ind[7]{},l=1;double a[7][8]{},beta[7]{};
    for(int i=0;i<6;i++)if(m>>i&1)ind[l++]=i+1;
    for(int i=0;i<l;i++){for(int k=0;k<l;k++)a[i][k]=G[ind[i]][ind[k]];a[i][l]=b0[ind[i]];}
    for(int i=0;i<l;i++){
     assert(a[i][i]>.001);
     for(int j=i+1;j<l;j++){
      double tmp=a[j][i]/a[i][i];
      for(int k=i;k<=l;k++)a[j][k]-=tmp*a[i][k];
     }
    }
    double val=0;
    for(int i=l-1;i>=0;i--){
     double u=a[i][l];for(int k=i+1;k<l;k++)u-=beta[k]*a[i][k];
     beta[i]=u/a[i][i];val+=beta[i]*b0[ind[i]];
    }
    double fee=.42*d*hits0[g][j]/cap0[g]+k0*(d+1)/cap0[g];
    for(int i=0;i<6;i++)if(m>>i&1)fee+=price[i];
    val-=cost*fee;
    if(val>top){
     for(int i=0;i<k;i++){c.v[i]=beta[0];for(int t=1;t<l;t++)if(i>>(t-1)&1)c.v[i]+=beta[t];}
     c.linear=true;best=c;top=val;
    }
   }''')
swap('   out<<g','   flagout<<g<<" "<<j<<" "<<r.linear<<"\\n";out<<g')
swap('string key=argv[i];','string key=argv[i];flagout.open("meta/"+key+".lin");')
swap('  cerr<<key','  flagout.close();cerr<<key')
(lab/'hybrid.cpp').write_text(src)
src=(lab/'atlas.cpp').read_text()
swap('struct Bundle{','struct Bundle{\n bool linear=false;')
swap('  ifstream f("models/', '  ifstream f2("meta/"+file.substr(1)+".lin");ifstream f("models/')
swap('   assert(f);record.push_back(u);',r'''   int g2,j2,tag;f2>>g2>>j2>>tag;assert(f2&&g==g2&&j==j2);
   if(tag){
    u.linear=true;u.scale=0;u.flip=-1;
    for(int i=0;i<u.bits;i++)u.order[i]=lround(u.value[1<<i]-u.value[0]);
    double delta=0,count=0;
    for(int a=0;a<u.n;a++){
     for(int i=0;i<u.bits;i++)if(a>>i&1)u.key[a]+=u.order[i];
     delta+=u.h[a]*(u.value[a]-u.key[a]);count+=u.h[a];
    }
    u.offset=lround(delta/count);
   }
   assert(f);record.push_back(u);''')
swap('  if(!u.m)return 0;', '  if(!u.m||u.linear)return 0;')
swap('for(auto&u:record)if(u.m)', 'for(auto&u:record)if(u.m&&!u.linear)')
swap('   if(u.m)for(int j=0;j<(u.n+D-1)/D;j++)','   if(u.m&&!u.linear)for(int j=0;j<(u.n+D-1)/D;j++)')
swap('u.offset+(u.m?u.scale*values[u.codes[a/D]][a%D]:0)','u.offset+(u.linear?a:(u.m?u.scale*values[u.codes[a/D]][a%D]:0))')
(lab/'hy_atlas.cpp').write_text(src)

