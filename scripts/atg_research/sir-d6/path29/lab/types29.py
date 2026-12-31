from twentynine import *
def source():
 s=(lab29/'side29.cpp').read_text()
 i=s.index('constexpr int C=')
 j=s.index('struct E')
 s=s[:i]+s[j:]
 s=s.replace('int16_t id[N]','int16_t id[5]')
 s=s[:s.index('struct Cost{')]+'''struct Scores{float delta[2][160][span]{};};
void gather(const string&part){
''' +s[s.index(' step28::Table'):]
 s=s.replace('auto ls=files("select");vector<string>out(ls.size()),feat(ls.size());','auto ls=files(part);vector<string>out(ls.size());vector<vector<Scores>>all(ls.size());').replace('Source d(m,"select");','Source d(m,part);')
 i=s.index('   vector<Cost>');j=s.index('   for(int r=j;',i)
 s=s[:i]+'''   int kind=-1,level=-1,changed=0,unstable=0,n=0;
   double a[2][160][span]{};
''' +s[j:]
 i=s.index('     for(int type=');j=s.index('    }else x.u=512;',i)
 s=s[:i]+'''     if(kind<0){kind=e.extra.quality;level=d.s[r].layer;}
     changed+=kind!=e.extra.quality;unstable+=level!=d.s[r].layer;n++;
     for(int type=0;type<2;type++)
      for(int u=-limit;u<=limit;u++)a[type][x.id[3]][u+limit]+=price[original][e.y]-price[x.score(u,type)][e.y];
''' +s[j:]
 s=s[:s.index('   for(int type=0;type<2;type++)for(int method=')] + r'''   assert(kind>=0&&level>=0);auto&b=all[i].emplace_back();
   for(int t=0;t<2;t++)for(int g=0;g<160;g++)for(int z=0;z<span;z++)b.delta[t][g][z]=float(a[t][g][z]);
   result<<m.id<<','<<int(v.seq)<<','<<kind<<','<<level<<','<<n<<','<<changed<<','<<unstable<<','<<base.total<<','<<digest<<'\n';
   j=k;
  }
  out[i]=result.str();if(i%7==0)cerr<<part<<" "<<m.id<<" "<<omp_get_wtime()-t<<endl;
 }
 string p="i,frame,kind,level,n,changed,unstable,base,digest\n";
 ofstream bin("path29/work/"+part+".grid",ios::binary);
 for(int i=0;i<ls.size();i++){
  p+=out[i];bin.write((char*)all[i].data(),sizeof(Scores)*all[i].size());
 }
 bin.close();assert(bin);p5::save5("path29/tables/"+part+"_frame.csv",p.data(),p.size());
}
}
int main(){setup();side29::gather("select");side29::gather("train");}
'''
 put(lab29/'grid29.cpp',s)
if __name__=='__main__':source()
