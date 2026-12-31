#include "line32.hpp"
int main(){
 string data="part,i,regular,NST,plane,clips,firstParity,bad2d,bad1d\n";
 for(string name:{"select","train"}){
  auto all=files(name);vector<string> output(all.size());
  #pragma omp parallel for num_threads(2)schedule(dynamic)
  for(int i=0;i<all.size();i++){
   const auto&m=all[i];::Input x(m);Extra s(m);local32::Scan bank;
   int a[2]{},error[2]{},clipped=0,parity=0,blocks=0;
   for(int j=0;j<x.n;j++){
    auto&e=x[j];auto&z=s[j];bank.pre(z);blocks+=bool(z.flag&8);parity+=bank.parity;
    if(which(e)>=0){
     auto u=bank.value(e,z);int k=local32::Grid::nst(e);a[k]++;
     if(!u.valid)clipped++;
     else if(u.sum()!=z.val[14]||u.count()!=z.val[15])error[k]++;
    }
    bank.update(e,z,e.y);
   }
   assert(!bank.parity);
   ostringstream l;l<<name<<','<<m.id<<','<<a[0]<<','<<a[1]<<','<<blocks<<','<<clipped<<','<<parity<<','<<error[0]<<','<<error[1]<<'\n';output[i]=l.str();
  }
  for(auto&r:output)data+=r;
 }
 p5::save5("path32/tables/line.csv",data.data(),data.size());
}
