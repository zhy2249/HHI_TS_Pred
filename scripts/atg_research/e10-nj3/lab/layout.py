from fields import *
from extra_fields import extra
def setup():
 output=[];st=0
 for f in range(2,7):
  d,e,a,blocked=origins[f]
  for j,s in enumerate(extra(f)):a['E'+str(f)+'_'+str(j)]=(s,'E',groups[f][0])
  for j,(k,(s,kind,src0))in enumerate(a.items()):
   b=prune(d if kind in 'Bb'else e,s)
   output.append(dict(family=f,slot=j,name=k,gate=kind,source=src0,trail=int('trail.'in ''.join(b)),formula=s))
 return output
inventory=setup();inv={f:[z for z in inventory if z['family']==f] for f in groups}
width=[0,0]+[len(inv[f]) for f in groups]
def task_header(f):
 return '''    [[maybe_unused]] const auto &p=memory;
    [[maybe_unused]] const auto *t=texture9;
    [[maybe_unused]] const unsigned ctx=c;
    [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
    [[maybe_unused]] const int x=uint8_t(a.x), y=uint8_t(a.y),u=spectra[0],v=spectra[1],s=a.ptr,N=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0,k=uint8_t(a.kind);
    [[maybe_unused]] const int mass=spectra[2],occ=spectra[3];
'''
def block(f,index,op):
 d,e,_,_=origins[f];out=task_header(f)
 for b in (0,1):
  es=[j for j in index if (inv[f][j]['gate']in 'Bb')==bool(b)]
  if not es:continue
  equations=prune(d if b else e,' '.join(inv[f][j]['formula']for j in es))
  if b:
   out+='    {\n      [[maybe_unused]] const Point a=point(*this,c,m,raw);\n'
  out+=''.join(('      'if b else'    ')+'[[maybe_unused]] '+z+'\n'for z in equations)
  for j in es:out+=('      'if b else'    ')+op(j,inv[f][j])+'\n'
  if b:out+='    }\n'
 return out
def write0():
 write(tables/'addresses.csv',inventory)
 h='constexpr int W[7]={'+','.join(map(str,width))+'};\n'
 for k0,a0 in [('isTrace',lambda r:r['trail']),('kind',lambda r:'ABCbcE'.index(r['gate'])),('owner',lambda r:r['source']-3 if r['family']==6 else 0)]:
  h+='constexpr int '+k0+'[7][160]={{},{},\n'+',\n'.join('{'+','.join(str(a0(k))for k in inv[g])+'}'for g in groups)+'};\n'
 put(meta/'data.h',h)
 print('width',width,[(f,sum(q['trail']==0 for q in inv[f])) for f in groups])
if __name__=='__main__':write0()
