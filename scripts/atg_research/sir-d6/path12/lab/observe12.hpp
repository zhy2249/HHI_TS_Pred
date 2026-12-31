#pragma once
#include "pulse11.hpp"
#include "view9.hpp"
namespace study12{
using namespace future9;
struct Charged{
 uint16_t c,u,m,v,b,r;
 uint8_t task,y,start,slot; // Current, 567, before and after centering, actual delivered
};
static_assert(sizeof(Charged)==16);
inline string dest(int id){return "path12/work/"+to_string(id);}
inline vector<Charged> charged(const Meta&m){return get7<Charged>(dest(m.id)+".event",m.n+m.ep);}
inline double prob(int q){return q==512?.5:(q+.5)/512.;}
inline double wgt(int q){return prob(q)*(1-prob(q));}
inline double clip12(double x,double mx){return max(-mx,min(mx,x));}
}
