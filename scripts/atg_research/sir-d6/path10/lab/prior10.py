from robust10 import *
def generate():
 s=(lab10/'decay10.hpp').read_text().replace('path10/work/scaled','path10/work/fresh')
 s=patch(s,'branch(6),rule(k)','branch(6),rule(0)')
 s=patch(s,' int it=0;',' int it=0;float penalty=1.f;')
 s=patch(s,'step(Extended){','step(Extended){\n  penalty=k==0?1.f:k==1?.5f:1.f;')
 s=patch(s,'*lr/.0028f','*penalty*lr/.0028f')
 put(lab10/'prior10.hpp',s)
 s=(lab10/'slow10.cpp').read_text().replace('decay10.hpp','prior10.hpp').replace('scaled','fresh').replace('Strain','Btrain')
 put(lab10/'fresh10.cpp',s)
 for name in ['cast10','compare10']:
  s=(lab10/(name+'s.cpp')).read_text().replace('scaled','fresh')
  if name=='compare10':s=patch(s,'max(0,k),128','0,128')
  put(lab10/(name+'f.cpp'),s)
 (work10/'fresh').mkdir(exist_ok=True)
if __name__=='__main__':generate()

