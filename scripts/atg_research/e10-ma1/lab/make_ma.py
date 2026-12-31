from config import *
def edits(source):
 files={};snap=zipfile.ZipFile(source)
 def get(name):
  if '/'not in name:name='Lib/CommonLib/'+name
  return snap.read('source/'+name).decode()
 def save(name,body):
  if '/'not in name:name='Lib/CommonLib/'+name
  files['source/'+name]=body.encode()
 def block(x,a,b,y):return x[:x.index(a)]+y+x[x.index(b,x.index(a)):]
 t=get('TypeDef.h')
 checks=[]
 for g in indices:
  checks.append(f'(JVET_BJUT_ATG_E10=={g} && ('+' || '.join('JVET_BJUT_ATG_MA1=='+str(x)for x in extra(g))+'))')
 t=replace(t,'#define JVET_BJUT_ATG_E10 3\n','''#define JVET_BJUT_ATG_E10 3
// MA1 (M1 ablation) 0 original M1, 1..7 syntax bundles, 10..29 only
// family id-10, 30..49 without family id-30. 50+ as in the manifest.
#ifndef JVET_BJUT_ATG_MA1
#define JVET_BJUT_ATG_MA1 0
#endif
#if (JVET_BJUT_ATG_E10 == 0 && JVET_BJUT_ATG_MA1 != 0) || (JVET_BJUT_ATG_E10 && !CABAC_RETRAINED_INIT)
#error "Invalid MA1 baseline"
#endif
#if !( (JVET_BJUT_ATG_MA1 >= 0 && JVET_BJUT_ATG_MA1<=7) || (JVET_BJUT_ATG_MA1>=10 && JVET_BJUT_ATG_MA1<=49) || '''+' || '.join(checks)+''')
#error "Unknown MA1 group and method"
#endif
''')
 save('TypeDef.h',t)
 t=get('CommonDef.h')
 t=replace(t,'constexpr unsigned limit = 3;','constexpr unsigned limit = 283;')
 t=block(t,'constexpr unsigned code(unsigned m)','enum Inputs :','''// Each group can decode its unmodified M1 and syntax-only ablations.
// Refit models use separate binaries and must agree exactly on identity.
extern const unsigned maConfigured;
inline unsigned code(unsigned m) {
 if ((m&3)!=profile) return 0;
 const unsigned id=m>>2;
 return !id ? identity : 0xD900u + 256*profile + id;
}
inline unsigned fromCode(unsigned tag) {
 if(tag==identity)return maConfigured<50 ? profile:0;
 const unsigned id=tag-(0xD900u+256*profile);
 if(id==0||id>70)return 0;
 if(maConfigured>=50 ? id!=maConfigured : (id>=50||id==8||id==9))return 0;
 return profile+4*id;
}
inline int encoderMode() {return int(profile+4*maConfigured);}
inline bool maEnabled(unsigned m,unsigned family) {
 constexpr uint32_t mask[71]={'''+','.join(hex(choices(2,x) if x in specs()or x>=50 else 0) for x in range(71))+'''};
 return ((mask[m>>2]>>family)&1)!=0;
}
''')
 save('CommonDef.h',replace(t,'return m == profile && (inputs & flags) != 0;', 'return (m&3) == profile && (inputs & flags) != 0;'))
 t=get('Contexts.h')
 t=replace(t,'    if (!inter) return raw;','    if (!inter || !maEnabled(mode,families[ctx])) return raw;')
 t=replace(t,'    if (a.qp>0 && a.qp<=94) {','    if (!maEnabled(mode,families[ctx])) {slot=-1;return raw;}\n    if (a.qp>0 && a.qp<=94) {')
 t=replace(t,'    slot=I;\n    if constexpr(I>=0){','''    unsigned ma=mode>>2;
    if(ma==66||ma==67){slot=-1;return parallel(r,d);}
    if(ma==68)d=0;
    slot=I;
    if constexpr(I>=0){''')
 t=replace(t,'    if (g == 12) return raw;','    if (g == 12 || !maEnabled(mode,g)) return raw;')
 save('Contexts.h',t)
 t=get('Lib/DecoderLib/VLCReader.cpp')
 t=replace(t,'E10 model mismatch: use matching E10 Light group and revision','MA1 / M1 model mismatch')
 t=replace(t,'    msg(INFO, "E10 Light model=%s sampling=%s group=%u identity=0x%04X\\n", e10::revision,\n        e10::profile == 2 ? "none" : "unified",\n        pcSPS->m_e10Mode, e10::code(pcSPS->m_e10Mode));','    msg(INFO,"EXPERIMENT: MA1-r1 group=%u variant=%u identity=0x%04X base=%s\\n",e10::profile,pcSPS->m_e10Mode>>2,e10::code(pcSPS->m_e10Mode),e10::revision);')
 save('Lib/DecoderLib/VLCReader.cpp',t)
 t=get('App/EncoderApp/encmain.cpp')
 t=replace(t,'  fprintf(stdout, "E10 Light group=%u model=%s\\n", e10::profile, e10::revision);','  fprintf(stdout,"EXPERIMENT: MA1-r1 group=%u variant=%u identity=0x%04X base=%s\\n",e10::profile,e10::maConfigured,e10::code(e10::encoderMode()),e10::revision);')
 save('App/EncoderApp/encmain.cpp',t)
 t=get('E10Models.inl').splitlines()
 bits=rows(meta/'table_bits.csv')
 for a in bits:
  g=int(a['group']);arr=a['array'];table=int(a['array_index'])+(292 if arr=='fullScore' else 0)
  for i in map(int,a['source_lines'].split('|')):
   line=t[i-1]
   if arr in ['coeff','joint']:
    q=re.fullmatch(r'(.+?(?:part|weight)<\d+>\(\d+,\s*)(.*)(\);)',line)
   else:q=re.fullmatch(r'(.+?(?:weights|fullScore)\[\d+\]\[)(.*)(\];)',line)
   assert q,(i,line)
   terms=q[2].split(' | ');assert len(terms)==6
   t[i-1]=q[1]+' | '.join(f'(maKeep<{table},{k}> ? ({cond}) : 0)'for k,cond in enumerate(terms))+q[3]
 t='\n'.join(t)+'\n'
 nms={1:[('weights','vrm')],2:[('coeff','w1')],3:[('joint','joint4'),('fullScore','joint8')]}
 for g in indices:
  for name0,new in nms[g]:
   pattern=r'alignas\(64\)[^\n]+? '+name0+r'\[\]\[\d+\][^\n]*\n.*?\n\};'
   src=re.search(pattern,t,re.S)
   assert src,name0
   t=t[:src.start()]+f'#if JVET_BJUT_ATG_MA1 >= 50 && JVET_BJUT_ATG_MA1 != 66 && JVET_BJUT_ATG_MA1 != 68\nstatic constexpr auto& {name0}=::ma1::{new};\n#else\n'+src[0]+'\n#endif'+t[src.end():]
 head='''// MA1 fixed-address ablations. Compile-time masks remove excluded address comparisons.
namespace e10 {const unsigned maConfigured=JVET_BJUT_ATG_MA1;}
namespace ma1 {
'''
 for g in indices:
  masks0={int(s.split()[0]):list(map(int,s.split()[1:])) for s in (meta/f'{g}_restriction.txt').read_text().splitlines()}
  for x in extra(g):
   if x in [66,68]:continue
   other=58 if x==67 else x
   w=(root/'models'/f'{g}_{other}.inl').read_text()
   head+=f'#if JVET_BJUT_ATG_E10=={g} && JVET_BJUT_ATG_MA1=={x}\n'
   for _,n in nms[g]:
    tag=re.search(r'alignas\(64\)[^\n]+? '+n+r'\[\d+\]\[\d+\] = \{\n.*?\n\};',w,re.S)
    assert tag,n
    head+=tag[0]+'\n'
   head+='constexpr uint8_t keep[]={' + ','.join(str(u)for u in masks0[other])+'};\n#endif\n'
 head+='''}
#if JVET_BJUT_ATG_MA1 >= 50 && JVET_BJUT_ATG_MA1 != 66 && JVET_BJUT_ATG_MA1 != 68
template<int T,int B>inline constexpr bool maKeep=bool((ma1::keep[T]>>B)&1);
#else
template<int T,int B>inline constexpr bool maKeep=true;
#endif
'''
 save('E10Models.inl',replace(t,'#pragma once\n','#pragma once\n'+head))
 return files
def produce():
 assert sha(m1)=='39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71'
 updates=edits(m1)
 f=root/'source.zip'
 with zipfile.ZipFile(m1)as z,zipfile.ZipFile(f.with_suffix('.new'),'w')as out:
  for name in z.namelist():
   new=zipfile.ZipInfo(name,(2026,12,26,0,0,0));new.external_attr=0o100644<<16
   if name.endswith("/"):out.writestr(name,b"");continue
   data=updates[name]if name in updates else z.read(name)
   out.writestr(new,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=4)
   t=proj/name;t.parent.mkdir(exist_ok=True,parents=True);t.write_bytes(data)
 f.with_suffix('.new').replace(f)
 with zipfile.ZipFile(m1)as z,zipfile.ZipFile(f)as out:
  assert z.namelist()==out.namelist()and not out.testzip()
 log('source',len(updates),sha(f))
if __name__=='__main__':produce()
