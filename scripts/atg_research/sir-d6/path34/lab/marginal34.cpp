#include "stream34.hpp"
namespace reach34{
struct Matrix {Weight b[8][80][32]{};};
void score(string part){
 auto ls=files(part);auto out=make_unique<Matrix[]>(ls.size());
 evaluate(part,"coordinate",[&](const Meta&m,int j,const Keys&q,int k,double a,double y,double h){
  for(int r=0;r<80;r++)out[j].b[k][r][q.a[r]].add(a,y,h);
 });
 p5::save5("path34/work/"+part+".slots",out.get(),sizeof(Matrix)*ls.size());
}
}
int main(){setup();pull29::load();reach34::score("select");reach34::score("train");}
