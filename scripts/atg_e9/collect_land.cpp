#include "spatial.hpp"
int main(int argc,char**argv){
 string dir=argv[1];auto jobs=split(dir,argv[2]);vector<string> names;
 More initial;initial.names=&names;initial.make(Geo{},View{},0,0,0,States{});verify(initial.n<=256,"too many land columns");
 ofstream fields(dir+"/land_names.txt");for(auto &f:names)fields<<f<<"\n";fields.close();
 cout<<initial.n<<" fields"<<endl;
 #pragma omp parallel for schedule(dynamic)
 for(int k=0;k<int(jobs.size());k++){
    const auto &v=jobs[k];string folder=dir+"/land/"+v.key;
    auto block=take<Packet>(folder+"/nodes.bin");
    size_t pos=0;Map now,past;
    ofstream files[NUM];for(int g=0;g<NUM;g++)files[g].open(folder+"/"+to_string(g)+".u16",ios::binary);
    for(int i=0;i<v.count;i++){
       Geo geo;Picture f(v.path,v.key,i);auto model=take<uint16_t>(keyfile(dir,v,i)+".m");size_t j=0;
       for(auto x:f.events){
          if(x.ctx>=65534)continue;
          while(pos<block.size()&&block[pos].frame==unsigned(i+1)&&block[pos].tick<=j)geo.enter(block[pos++],now,past);
          auto &a=f.view.at(j);unsigned g=Atg82::families[x.ctx];
          More z;z.make(geo,a,g,x.st>>6,model.at(j),f.sts.at(j));
          files[g].write((const char*)z.u,z.n*2);
          geo.update(g,model.at(j++),x.x,a);
       }
       while(pos<block.size()&&block[pos].frame==unsigned(i+1)){verify(block[pos].tick==j,"end tick");geo.enter(block[pos++],now,past);}
       now.assign(geo.node,geo.cur);swap(now,past);now.clear();
    }
    verify(pos==block.size(),"all blocks");
    #pragma omp critical
    cout<<v.key<<endl;
 }
}
