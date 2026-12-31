"""Generate constant-index kernels for the three fitted views, without divisions in threshold-only tests."""
from emitS import *
import re
def model():
    first=(t/'radius13.hpp').read_text()
    ids=list(map(int,re.search(r'for\(int z:\{([0-9,]+)\}',first)[1].split(',')))
    assert len(ids)==44
    features=['int(q)','int(c)','int(r)','int(q)-int(r)+512']+[f'int({field(x)})' for x in ids]
    vals=re.findall(r'\bstore\((.*?)\);',first.split('// 48 fields')[1].split('// 80 fields')[0])
    assert len(vals)==32
    features+=vals+[None]*36
    second=(t/'hazard13.hpp').read_text()
    vals=re.findall(r'\badd\((.*?)\);',second)
    assert len(vals)==66
    features+=vals
    assert len(features)==182
    src='''// S13. Output is a correction to the effective row. No feedback of the corrected row.
#pragma once
#include "AtgPath.h"
#include "AtgE4.h"
namespace Atg9 {
'''
    lookup={};rows0=[]
    for cls in 'ABCD':
        for g in [12,13]:
            terms=[]
            for rec in (r/('halo13'+cls)/f'{g}.fit').read_text().splitlines():
                a=list(map(int,rec.split()));g0,j,depth=a[:3]
                flags=[]
                assert g0==g and j==len(terms)
                for i in range(depth):
                    key,k=a[3+2*i:5+2*i]
                    assert features[key]is not None and 0<=k<65535
                    flags.append(f'(unsigned(f{key}>{k})<<{i})')
                values=a[3+2*depth:]
                assert len(values)==1<<depth
                label=cls+f'13_{g}_{j}'
                src+=f'inline constexpr int8_t {label}[]={{'+','.join(map(str,values))+'};\n'
                terms.append((a[3:3+2*depth:2],label+'['+' | '.join(flags)+']'))
                rows0.append(dict(view=cls,group=g,term=j,depth=depth,bytes=len(values)))
            lookup[cls,g]=terms
    allUsed=set(key for grp in lookup.values()for refs,q in grp for key in refs)
    assert all(not 80<=key<116 for key in allUsed)
    start=r'''  const auto &a=p.a;
  const auto &e=p.evidence;
  using std::min;
  using std::max;
  using AtgPath::bucket;
  const unsigned q=m;
  const auto fast=model.getStateUsed();
  const auto slow=model.getState();
  const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  const int X=a.x,Y=a.y,s=a.ptr,last=int(end),endX=p.spectra[0],endY=p.spectra[1];
  const int px=X-1,py=Y-1,ex=endX-1,ey=endY-1;
  const int R=px*px+py*py+1,T=ex*ex+ey*ey+1;
  const int known=a.sub>1&&a.group==1&&a.nz==1;
  auto bits=[](int v){return int(AtgPath::bucket(unsigned(v)));};
  auto cap=[](int v){return std::min(255,v);};
  auto scale=[](int k,int n){return (256*k)>>std::clamp(n-1,0,9);};
  auto nbits=[](int k){return int(AtgPath::bucket(std::max(0,k)));};
  const int x0=scale(px,a.lw),y0=scale(py,a.lh),u0=scale(ex,a.lw),v0=scale(ey,a.lh);
  const int A=1+x0*x0+y0*y0,B=1+u0*u0+v0*v0;
  const int D=std::abs(x0*v0-u0*y0),radial=x0*u0+y0*v0;
  const int k=a.kind,mass=p.spectra[2],occ=p.spectra[3],energy=mass-occ;
  const int n=known?std::min(16,int(a.step)):0;
  const int U=ex,V=ey;
  auto ratio=[](int l,int d){return int(std::min(511LL,128LL*l/std::max(1,d)));};
'''
    # Identifiers X,Y are one based in the first view, zero based in the second.
    for idx in range(116,182):
        features[idx]=re.sub(r'\bX\b','px',features[idx])
        features[idx]=re.sub(r'\bY\b','py',features[idx])
    for idx in range(48,len(features)):
        if features[idx]is None:continue
        features[idx]=re.sub(r'x\[(\d+)\]',lambda match:'int('+field(int(match[1]))+')',features[idx])
    start=re.sub('^  (const |auto )',r'  [[maybe_unused]] \1',start,flags=re.M)
    kernels=''
    for g in [12,13]:
        for typ in ['C','D']:
            visible=sorted({i for n0 in ['A','B',typ]for idx,_ in lookup[n0,g] for i in idx})
            code=start
            for idx in visible:code+=f'  const int f{idx}=int({features[idx]});\n'
            for tag in ['A','B',typ]:
                code+=f'  const int z{tag}='+'+\n    '.join(expr for indexes,expr in lookup[tag,g])+';\n'
            code+=f'  const int sum=(zA+zB+2*z{typ})/4;\n'
            code+='''  const int delta=(23*sum+(sum<0?-32:32))/64;
  return delta?AtgE4::odds[(48+std::clamp(delta,-48,48))*512+m]:m;
'''
            kernels+=f'template<class Model> inline unsigned spectral{g}{typ}({decl})\n'+'{\n'+code+'}\n'
    kernels+='''template<class Model>
inline unsigned spectrum(const AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  if (p.a.inter)
  {
    if (p.mode==34 || p.mode==35)return m;
    return g==12?spectral12D(p,c,r,m,previous,model):spectral13D(p,c,r,m,previous,model);
  }
  if(g==13)return spectral13C(p,c,r,m,previous,model);
  if(p.mode==35)return m;
  return spectral12C(p,c,r,m,previous,model);
}
} // namespace Atg9
'''
    save(r/'table13.csv',rows0)
    print('features',len(allUsed),'bytes',sum(v['bytes']for v in rows0))
    out=src+kernels
    (r/'spectrum13.h').write_text(out)
    return out
if __name__=='__main__':model()
