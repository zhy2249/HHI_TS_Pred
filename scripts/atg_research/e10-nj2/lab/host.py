from play import *
base=L/'HHI';src=proj/'source';kernels=get('dictionaries')
def initial():
 proj.mkdir(exist_ok=True)
 for f in ('Makefile','CMakeLists.txt','CMakePresets.json','COPYING'):
  if not(proj/f).exists():shutil.copyfile(base/f,proj/f)
 for t in ['source','cmake','cfg','thirdparty','models','tests','scripts']:
  if not (proj/t).is_dir():shutil.copytree(base/t,proj/t)
def orig(s):return (base/'source'/s).read_text()
def unique(code):
 return re.sub(r'\bq(\d+)\b',r'z\1',code)
def genKernel(label,t,off,ix):
 g=int(t>0)
 v0=unitlist(label)
 def qdefs(txt,ids,sub=False):
  codes0=[(re.findall(r'\bq\d+',line)[0],line.strip())for line in txt.splitlines() if re.match(r' +const (uint16_t|int) q\d+=',line)]
  needed=set(re.findall(r'\bq\d+', ' '.join(address[i]for i in ids)));use=[]
  for q,line in reversed(codes0):
   if q in needed:
    use.append(unique(line) if sub else line);needed.update(re.findall(r'\bq\d+',line))
  return ''.join('    '+s+'\n'for s in reversed(use))
 groups=[[],[],[],[]]
 for j,(i,co,step,zero,values) in enumerate(v0):
  k=co[max(t-1,0)]*step
  if not k:continue
  assert i in set.union(*banks0[g])
  # A addresses do not consume any slots overwritten by projectScale.
  if i<40:assert not (set(map(int,re.findall(r't\[(\d+)\]',address[i])))&(set(range(44,52))|set(range(57,62))))
  ch=0 if i<40 else 1 if i<88 and i<(80 if g else 56)else 2 if i<88 else 3
  groups[ch].append((off+j,i,k,zero))
 out=f'''  case {ix}: // {label}, {roles[t]}
  {{
    [[maybe_unused]]const auto &p=memory;
    [[maybe_unused]]const int r=raw,w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
    int d0=0,d1=0,d2=0,d3=0;
'''
 if groups[0]:
  out+='    [[maybe_unused]]const unsigned ctx=c;\n    const auto*t=texture9;\n'
 if groups[1]or groups[2]:
  out+=f'    const Point a=point(*this,c,m,raw);\n    [[maybe_unused]]constexpr int g={g};\n'
  out+=qdefs(extract('request',g),[i for j,i,k,z in groups[1]+groups[2]])
 out+=qdefs(extract('additive',g),[i for j,i,k,z in groups[3]],True)
 # Each physical row appears only once, even when signs and shifts differ.
 count=0
 for ch,rows0 in enumerate(groups):
  if not rows0:continue
  flag={0:'this->a.inter',2:'!(this->a.qp>0 && this->a.qp<=94)'}.get(ch)
  if flag:out+='    if('+flag+') {\n'
  prefix0='      ' if flag else '    '
  shift=sum(k*z for j,i,k,z in rows0)
  if shift:out+=f'{prefix0}d{ch} += {-shift};\n'
  for j,i,k,z in rows0:
   a=unique(address[i]) if ch==3 else address[i]
   out+=f'{prefix0}d{count%4} {"+=" if k>0 else "-="} njCell<{abs(k)}>({j},{a});\n'
   count+=1
  if flag:out+='    }\n'
 return out+'    return finish(raw, (d0+d1)+(d2+d3));\n  }\n'
def source():
 offsets={};buf=[];bodies=[]
 for ix,b in enumerate(kernels):
  if not b['description'].startswith('3 '):continue
  name=b['tag'];offsets[name]=len(buf);u=unitlist(name)
  for i,vec,step,z,x in u:
   codes0=[x[j]+(x[32+j]<<4)for j in range(32)]
   buf.append('  {'+','.join(map(str,codes0))+'}, // '+name+' '+names[i])
  for t in ([0]if b['section']=='0'else[1,2,3]):bodies.append(genKernel(name,t,offsets[name],1024+4*ix+t))
 return '''namespace e10 {
namespace {
// NJ2. Four-bit fixed cells. Physical table storage is shared by the three secondary tasks.
// Signed task-specific power-of-two weights and constant offsets are folded into the caller.
alignas(64) constexpr uint8_t njShared[][32]={
'''+ '\n'.join(buf)+'''
};
template<unsigned Step> inline int njCell(unsigned row, unsigned addr)
{
  const unsigned data=njShared[row][addr & 31];
  return int(Step*((data >> (4*(addr >> 5))) & 15u));
}
}
unsigned State::njLearned(unsigned id,unsigned c,unsigned raw,const BinProbModel_Std&m)const
{
  switch(id) {
'''+''.join(bodies)+'''  default: return raw;
  }
}
} // namespace e10
'''
def descriptors():
 q=[]
 for t in modes:
  ids=[]
  for i,z in enumerate(map(int,t['units'].split())):
   label=kernels[z//4]['tag'];k=partkey(label,i)
   if k=='X':v=0
   elif k.startswith('legacy'):v=int(k[6:])+2
   else:v=1024+z
   ids.append(v)
  flags=511 if t['scope']!='0' else (448 if int(t['A'])or int(t['C'])else 0)|(31 if int(t['B'])or int(t['C'])else 0)
  q.append('  {{'+','.join(map(str,ids))+'},'+t['scope']+','+str(flags)+','+t['trail']+'}')
 return '''constexpr unsigned limit=%d;
inline constexpr uint16_t ids[limit+1]={0,%s};
struct NJPlan {uint16_t route[4];unsigned span,flags,trail;};
inline constexpr NJPlan njPlan[limit+1]={
  {},
%s
};
'''%(len(modes),','.join(t['sps']for t in modes),',\n'.join(q))
def produce(default='M34-ALL'):
 initial()
 f='Lib/CommonLib/TypeDef.h';s=orig(f).replace('JVET_BJUT_NJ1_MODE','JVET_BJUT_NJ2_MODE').replace('NJ1','NJ2')
 s=replace(s,'#define JVET_BJUT_NJ2_MODE 8','#define JVET_BJUT_NJ2_MODE '+tab[default,]['id'])
 s=replace(s,'JVET_BJUT_NJ2_MODE>290','JVET_BJUT_NJ2_MODE>'+str(len(modes)));put(src/f,s)
 f='Lib/CommonLib/CommonDef.h';s=orig(f)
 put(src/f,(s[:s.index('constexpr unsigned limit=290;')]+descriptors()+s[s.index('inline unsigned code(unsigned m)'):]).replace('JVET_BJUT_NJ1_MODE','JVET_BJUT_NJ2_MODE'))
 f='Lib/CommonLib/Contexts.h';s=orig(f)
 s=replace(s,'  unsigned njSelected(unsigned id,','  unsigned njLearned(unsigned id,unsigned c,unsigned raw,const BinProbModel_Std&m)const;\n  unsigned njSelected(unsigned id,')
 s=replace(s,'      return njSelected(k,c,raw,m);','      return k>=1024 ? njLearned(k,c,raw,m) : njSelected(k,c,raw,m);')
 put(src/f,s)
 f='Lib/CommonLib/E10Models.inl';s=orig(f)
 put(src/f,s[:s.rindex('#endif')]+source()+'#endif\n')
 for f in ['Lib/EncoderLib/VLCWriter.cpp','Lib/DecoderLib/VLCReader.cpp','App/EncoderApp/encmain.cpp']:
  put(src/f,orig(f).replace('NJ1','NJ2').replace('BVI-R1','NJ2-BVI'))
 for n,b in [('modes','modes'),('aliases','aliases'),('dictionaries','banks')]:shutil.copyfile(tables/(n+'.csv'),proj/('NJ2-'+b+'.csv'))
if __name__=='__main__':produce()
