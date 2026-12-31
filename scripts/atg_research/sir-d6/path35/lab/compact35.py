from variant35 import *
dual={'Flat':(False,False),'Eager':(True,False),'Split':(False,True),'Front':(True,True)}
def code35(label):
 z=work35/'Line35'
 early0,both=dual[label]
 definition=early() if early0 else tiny()
 definition=definition.replace('struct Model:std::conditional_t<Mode==2,Mid,Unused>{','struct Model{').replace('  int tilt,residual;','  int tilt,residual,score,slope;')
 definition=definition.replace('  struct Temporary{','  struct Temporary{')
 definition=definition.replace('    int carry=(residual+512)>>10,low=residual-carry*1024;', '''    if(k==1){
     d=_mm_adds_epi16(d,_mm_mulhrs_epi16(derivative,_mm_set1_epi16(residual*32)));
     return;
    }
    int carry=(residual+512)>>10,low=residual-carry*1024;''')
 body=(z/'RouteBin.cpp').read_text()
 if both:
  i=definition.index('  template<class P,class B>inline unsigned fast')
  j=definition.index('   if(k==1)anchor=pair;',i)
  definition=definition[:i]+'''  template<class P>inline unsigned mainRow(Temporary&t,const Reader&m,unsigned c,const P&p,int raw,unsigned r,unsigned pair,int k){
   t.k=k;
''' +definition[j:]
  old='  const unsigned row=stage2::state.fast(temp,stage2::model,ctxId,path,raw,probModel);'
  assert body.count(old)==1
  body=body.replace(old,'''  unsigned row;
  auto g=e10::families[ctxId];
  if(g==13&&path.a.kind>=2){
   int k=path.a.kind;temp.k=k;temp.role=12+std::min(4,k);temp.slot=13;temp.s=int(stage2::state.anchor&65535)-32768;
   row=stage2::state.tail(stage2::model,k,raw);
  }else{
   unsigned role;
   unsigned pair=choice33::score(path,ctxId,raw,probModel,role);
   row=stage2::state.mainRow(temp,stage2::model,ctxId,path,raw,role,pair,g==13?1:g==12?0:-1);
  }''')
 return definition,body
def make35(host,label):
 src=work35/'Line35';d=work35/label;d.mkdir(exist_ok=True)
 head,body=code35(label)
 put(d/'Basis35.h',head);put(d/'RouteBin.cpp',body)
 put(d/'Ratio28.h',(src/'Ratio28.h').read_text())
 subprocess.run(opts(host,'DecoderLib')+['-c',d/'RouteBin.cpp','-o',d/'RouteBin.o'],check=True)
 link(host,[work21/'Split21/Ctx.o',src/'RouteVLC.o',d/'RouteBin.o',work33/'Slim30_Small/Syntax.o'],exe(label))
 print(label,sha(exe(label)),flush=True)
if __name__=='__main__':
 for label in dual:make35(sys.argv[1],label)
