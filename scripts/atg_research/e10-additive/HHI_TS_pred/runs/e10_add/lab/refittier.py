from pathlib import Path as P
a=P('lab/addfit.cpp').read_text()
a=a[:a.index('int main(')]
a=a.replace('string dest){','string dest, int qp, int lim){')
a=a.replace('vector<A> data(n);','vector<A> data(n);vector<int> length(n,d);')
a=a.replace('auto &u=z.obs[i];auto &p=data[i];','auto &u=z.obs[i];if(z.raw[i].x[13] && z.raw[i].x[13]<=qp)length[i]=lim;auto &p=data[i];')
a=a.replace('for(int j=0;j<d;j++){codes','for(int j=0;j<length[i];j++){codes')
a=a.replace('auto&a=data[i];double p=', 'if(j>=length[i])continue;auto&a=data[i];double p=')
a=a.replace('int a=code[i];for(int h=', 'if(j>=length[i])continue;int a=code[i];for(int h=')
a=a.replace('i<n;i++)data[i].sum+=move', 'i<n;i++)if(j<length[i])data[i].sum+=move')
a=a.replace('it<4','it<5').replace('double ridge=12.','double ridge=8.')
a+='''
int main(){
 init();
 for(int r=0;r<512;r++)for(int t=-192;t<=192;t++)pi_[r][t+192]=1/(1+((511.5-r)/(r+.5))*exp(-t*step));
 for(string name:{"joint","focus","flow","cut"}){
   string p="tier/"+name+"/",out="retrained/"+name;
   fs::create_directories(out);fs::copy_file(p+"short",out+"/short",fs::copy_options::overwrite_existing);
   int qp=0,sz[20];ifstream shortplan(p+"short");shortplan>>qp;for(int&v:sz)shortplan>>v;
   #pragma omp parallel for schedule(dynamic)
   for(int g=0;g<20;g++){
    Learner z;z.load(".",g);ifstream in(p+to_string(g)+".add");int d,f;in>>d>>f;verify(d>=0&&f==6,"dimensions");
    z.track.resize(d);
    for(int j=0;j<d;j++){
      auto &b=z.track[j];for(auto&t:b.cut)in>>t.f>>t.t;
      for(auto&t:b.T){int w;in>>w;t.d=int(lround(w*.25));}verify(!in.fail(),"weight");
      for(int i=0;i<(int)z.raw.size();i++){
       int addr=0;for(int k=0;k<W;k++)addr|=int(z.raw[i].x[b.cut[k].f]<=b.cut[k].t)<<k;
       z.obs[i].bin[j]=addr;
      }
    }
    refit(z,d,out,qp,sz[g]);
   }
   cout<<name<<" fitted"<<endl;
 }
}
'''
P('lab/retrain.cpp').write_text(a)
kinds={'flow':([30,26,30,26,22,22,12,22,15,22,22,18,0,12,18,15,6,15,15,18],[18,15,18,15,10,12,4,10,10,10,12,6,0,4,10,8,2,8,8,8],95),
 'cut':([30,26,30,26,22,22,10,22,15,22,18,15,0,8,18,15,4,15,12,15],[22,15,18,18,12,15,4,12,10,10,12,6,0,4,10,8,0,8,8,8],93)}
for k,(long,short,qp) in kinds.items():
 d=P('tier')/k;d.mkdir(exist_ok=True);(d/'short').write_text(' '.join(map(str,[qp]+short))+'\n')
 for g,n in enumerate(long):
  f=str(g)+'.add';(d/f).write_text(P('lean',str(n),f).read_text()if n else '0 6\n')
