from common import *
def prepare():
 base=(lab/'affine.hpp').read_text().replace('"atom.hpp"','"calib.hpp"').replace('Atom','Item')
 for k,v in {'D6N':'Rows','baseWrite':'Write','baseRead':'Read','baseGate':'Gate','Inputs':'Left'}.items():base=base.replace(k,v)
 def region(s,a,b,x):return s[:s.index(a)]+x+s[s.index(b,s.index(a)):]
 base=base.replace('if(variant==0)return;','').replace('variant==1?retention(j):','').replace('if(!variant)continue;','').replace('if(variant)push','push').replace('if(variant==2)push','push')
 base=base.replace(' vector<Vec>x;', ''' bool dual(int i)const{return (variant&2)&&(i==0||i==4);}
 vector<Vec>x;''')
 base=region(base,'  c.ctx=x[v.in(0)]','  float y=0;', '''  c.ctx=Vec{};
  for(int i=0;i<F;i++)(dual(i)?c.dir:c.ctx).add(x[v.code(i,variant&1)]);
''')
 base=base.replace('push(e.in(i),key);','push(e.code(i,variant&1),dual(i)?dir:key);')
 base=base.replace('"work/"','"path2/work/"')
 put(srcdir/'project.hpp',base)
 for kind in ['train','score']:
  s=(lab/f'aff{kind}.cpp').read_text().replace('affine.hpp','project.hpp').replace('Atom','Item').replace('num_threads(3)','num_threads(2)').replace('mode<3','mode<4').replace('h<3;','h<4;').replace('k<=2;k++','k<=3;k++')
  s=s.replace('"S"+to_string','"P"+to_string').replace('tables/train','path2/tables/Ptrain').replace('tables/S','path2/tables/P')
  a=''' vector<Item>items(z.n);Suffix h;
   for(int j=0;j<int(z.n);j++){h.begin(w[j].flag);items[j].init(z[j],w[j],h);h.finish(z[j],w[j]);}
'''
  s=s.replace('vector<Chunk>rows;','vector<Chunk>rows;'+a).replace('Item f{};f.set(z[i],w[i]);','auto&f=items[i];')
  s=s.replace('for(unsigned i=0;i<a.n;i++)v[i].set(a[i],x[i]);','Suffix h;for(unsigned i=0;i<a.n;i++){h.begin(x[i].flag);v[i].init(a[i],x[i],h);h.finish(a[i],x[i]);}')
  s=s.replace('for(int j=1;j<=epo;j++)','for(int j=max(1,epo-1);j<=epo;j++)')
  put(srcdir/(kind+'.cpp'),s);compile2(kind)
if __name__=='__main__':prepare()
