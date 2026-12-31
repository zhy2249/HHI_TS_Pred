from twentyone import *
import compile16 as src
import numpy as np,inspect
def generate():
 old=src.cl;src.cl=work16/'definition'
 try:
  assert src.generate('Z4')==(lab16/'Sum384.inl').read_text()
  a=inspect.getsource(src.generate)
  a=a.replace('def generate(key):','def split_terms(key,sign):')
  a=a.replace('   seen=set()', '   seen=set();counts=[0,0]')
  a=a.replace("     l=a0[1]+' += '","""     slot=int(sign[g,h]<0);lane=2*slot+(counts[slot]&1);counts[slot]+=1
     l=a0[1][:-1]+str(lane)+' += '""")
  a=a.replace('inline unsigned finish(unsigned, int s){return unsigned(32768+std::clamp(s,-192,192));}', '''inline unsigned finish(unsigned, int plus,int minus){
 return unsigned(32768+std::clamp(plus+minus,-192,192))+(unsigned(32768+std::clamp(plus-minus,-192,192))<<16);
}''')
  ctx=vars(src).copy();exec(a,ctx)
  sign=np.fromfile(work21/'signs.data','i1').reshape(20,30)
  z=ctx['split_terms']('Z4',sign)
  out,n=re.subn(r'finish\(raw,\s*\(([ds])0\s*\+\s*[ds]1\)\s*\+\s*\([ds]2\s*\+\s*[ds]3\)\)',r'finish(raw,(\g<1>0+\g<1>1),(\g<1>2+\g<1>3))',z)
  assert n==35
  put(lab21/'Contributions21.inl',out)
 finally:src.cl=old
if __name__=='__main__':generate()
