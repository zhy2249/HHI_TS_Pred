#pragma once
#include "flat10.hpp"
#include "view9.hpp"
namespace fit11{
using namespace future9;
using namespace edge7;
struct Stamp11{
 uint16_t row,mid;
 int8_t local,adjust,path,edge;
};
static_assert(sizeof(Stamp11)==8);
inline string cache11(int id){return "path11/work/"+to_string(id)+".rec";}
template<class F11>void load11(const Meta&m,F11 fn){
 Input x(m);Extra z(m);auto rows=get7<Stamp11>(cache11(m.id),x.n);
 for(size_t j=0;j<x.n;j++){auto e=x[j];int y=e.y;e.y^=1;auto&b=z[j];int tag=task7(e,b);fn(e,b,rows[j],tag,y,j);}
}
}
