from five import *
def gate():
 s=(srcdir/'nodelearn.hpp').read_text()
 s=s[:s.index('constexpr Switch control')]+'''inline Switch rules(int mode,int kind){
 // kind 0 structural syntax, 1 coefficient regular, 2 bypass.
 switch(mode){
  case 0:return kind==0?Switch{1,1,0,0}:Switch{0,0,0,0};
  case 1:return kind==0?Switch{1,0,0,0}:Switch{0,0,0,0};
  case 2:return kind==0?Switch{1,1,0,0}:Switch{0,0,.125f,0};
  case 3:return kind==0?Switch{1,0,0,0}:Switch{0,0,.125f,0};
  case 4:return kind==0?Switch{1,1,0,1}:Switch{0,0,.125f,0};
  case 5:return kind==0?Switch{1,1,0,0}:Switch{.5f,0,0,0};
  default:abort();
 }
}
'''+s[s.index('inline float polarity'):]
 s=s.replace('if(variant&&k)','if(k)').replace('if(variant&&obs[i].where)','if(obs[i].where)')
 s=s.replace('fetch(v.where);auto&p=control[variant];','fetch(v.where);auto p=rules(variant,v.kind);').replace('auto&p=control[variant];','auto p=rules(variant,e.kind);')
 s=s.replace('control[variant].shrink','rules(variant,e.kind).shrink')
 put(srcdir/'switch.hpp',s)
 for tag in ('train','score'):
  s=(srcdir/('node'+tag+'.cpp')).read_text().replace('nodelearn.hpp','switch.hpp').replace('tables/N','tables/H').replace('"N"+','"H"+')
  put(srcdir/('gate'+tag+'.cpp'),s)
if __name__=='__main__':gate();compile5('gatetrain');compile5('gatescore')
