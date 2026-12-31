from export import *
def materialize(g):
 assert g in (4,8)
 code=127 if g==8 else 227
 hh=[];a8=[];a4=[]
 for j in range(4):
  f,q,prec=pick(code,j)
  target=a8 if prec==8 else a4
  start=len(target);powers=cc.Counter()
  for t in sorted(q['rules'],key=lambda r:r.get('power',0)):
   check_width(t,prec);powers[t.get('power',0)]+=1
   w=t['weights']
   if prec==4:w=[(w[l]&15)|((w[l+1]&15)<<4)for l in range(0,64,2)]
   target.append('{'+arr(t['fields'])+','+arr(t['thresholds'])+','+arr(w)+'}')
  assert len(target)==start+q['n']
  hh.append(arr([start,q['n'],powers[0],powers[0]+powers[1],powers[0]+powers[1]+powers[2]]))
 def block(label,x):return 'constexpr '+label+'[]={\n '+',\n '.join(x)+'\n};\n'
 txt=block('Head heads',hh)+block('T8 t8',a8)+(block('T4 t4',a4)if g==4 else'')
 assert 76*len(a8)+44*len(a4)+32+388==1672+76*47+420
 return txt
def create(g):
 code=127 if g==8 else 227
 dst=root/('slim'+str(g));dst.mkdir(exist_ok=True)
 for child in ('source','cmake','models','cfg','thirdparty','scripts','tests'):
  shutil.copytree(proj/child,dst/child,dirs_exist_ok=True)
 for child in ('CMakePresets.json','CMakeLists.txt','README.md','COPYING','Makefile'):shutil.copy2(proj/child,dst/child)
 d0=dst/'source/Lib/CommonLib'
 f=d0/'TypeDef.h';s=f.read_text()
 s=s[:s.index('// N1-V4 SplitFlag.')]+f'''// N1-V4 Q{g}. Standalone full N1 with F,H,A. 0 = retrained Current.
#ifndef JVET_BJUT_ATG_N1
#define JVET_BJUT_ATG_N1 {code}
#endif
#if JVET_BJUT_ATG_N1 != 0 && JVET_BJUT_ATG_N1 != {code}
#error Invalid N1-V4 standalone profile
#endif

'''+s[s.index('#ifndef ENABLE_TRACING',s.index('// N1-V4 SplitFlag.')):];put(f,s)
 f=d0/'N1Input.h';s=f.read_text()
 put(f,s[:s.index('constexpr bool valid')]+f'constexpr bool valid(unsigned id){{return id=={code};}}\n'+s[s.index('static_assert('):])
 put(d0/'N1Models.inl',materialize(g))
 s=(lab/'N1Score.h').read_text().replace('heads[4*id+kind]','heads[kind]')
 s=s[:s.index(' const unsigned type=')]+''' int d=0;
'''+s[s.index(' if constexpr(report)checks='):]
 s=s.replace('if(type==1||type==6){','if(kind){')
 if g==8:s=s.replace(' if(kind){',' {').split(' }else{')[0]+' }\n return oddsRow'+s.split(' return oddsRow')[-1]
 put(d0/'N1Score.h',s)
 log('build compact',g,code,sha(d0/'N1Models.inl'))
 r=run(['make','-j'],dst,'build',env={'HHI_JOBS':'2'})
 for app in ('EncoderApp','DecoderApp','DecoderAnalyserApp'):shutil.copy2(dst/'bin/release'/app,dst/app)
 put(meta/f'compact{g}.json',{f:sha(dst/f)for f in ['EncoderApp','DecoderApp','DecoderAnalyserApp']})
 log('pass',g,r)
if __name__=='__main__':create(int(sys.argv[1]))
