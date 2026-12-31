from spec import *
def expr(f,j):
 r=pools[f][j]
 if r['gate']!='E':return r['formula']
 u=learned[f][j-width[f]]
 assert all(0<=t<65535 for t in u['theta'])
 # For each threshold t < 65535, clip16(x)<=t exactly iff x<=t.
 return ' | '.join(f'((int({inputs(f)[i]})<={x})<<{k})'for k,(i,x)in enumerate(zip(u['idcs'],u['theta'])))
def body():
 packed=[];large=[];cases0=[]
 for q in get('banks'):
  assert sha(models/q['name'])==q['sha']
  f,cap,wb,z=model(q['name']);table=packed if wb==4 else large
  start=len(table)
  for i,x in enumerate(z):
   v=x[7:];assert wb!=8 or x[6]==128
   values=[v[k]+16*v[k+32]for k in range(32)]if wb==4 else [h-128 for h in v]
   table.append('  {'+','.join(map(str,values))+'}, // '+q['name']+' '+pools[f][x[0]]['name'])
  for t in range(4):
   v0=f"  case {int(q['id'])*4+t}: // {q['name']} task {t+1}\n  {{\n"
   keys=[(j,x) for j,x in enumerate(z) if x[t+1]]
   if not keys:cases0.append(v0+'    return raw;\n  }\n');continue
   v0+=task_header(f)+'    int s0=0,s1=0,s2=0,s3=0;\n'
   for late in range(2):
    used=[(j,x)for j,x in keys if (j>=cap)==bool(late)]
    if not used:continue
    v0+= '    if(!(this->a.qp && this->a.qp<=94))\n    {\n' if late else '    {\n'
    da,dc,_,_=origins[f]
    for local in range(2):
     rows0=[(j,x)for j,x in used if (pools[f][x[0]]['gate']in 'Bb')==bool(local)]
     if not rows0:continue
     if local:v0+='      {\n        [[maybe_unused]]const Point a=point(*this,c,m,raw);\n'
     space='        'if local else'      '
     prepared=prune(da if local else dc,' '.join(expr(f,x[0])for _,x in rows0))
     v0+=''.join(space+'[[maybe_unused]] '+s+'\n'for s in prepared)
     bias=0
     for j,x in rows0:
      w=x[t+1]*x[5];a=expr(f,x[0]);ix=start+j
      gated=pools[f][x[0]]['gate']=='A'
      if wb==4:
       ref=f'qpNibble({ix},{a})'
       if gated:ref=f'({ref}-{x[6]})'
       else:bias-=x[6]*w
      else:ref=f'qpOctet[{ix}][{a}]'
      v0+=space+('if(this->a.inter) 'if gated else '')+f"s{j%4} {'+='if w>0 else'-='} {abs(w)}*{ref};\n"
     if bias:v0+=space+f's0 += {bias};\n'
     if local:v0+='      }\n'
    v0+='    }\n'
   cases0.append(v0+'    return finish(raw,(s0+s1)+(s2+s3));\n  }\n')
 return '''namespace e10 {
namespace {
// Q2 uses one copy per physical table, plus compile-time task gains.
alignas(64) constexpr uint8_t qpPacked[][32]={
'''+'\n'.join(packed)+'''
};
alignas(64) constexpr int8_t qpOctet[][64]={
'''+'\n'.join(large)+'''
};
inline int qpNibble(unsigned i,unsigned a){return (qpPacked[i][a&31]>>((a>>5)*4))&15;}
}
unsigned State::qTwo(unsigned id,unsigned c,unsigned raw,const BinProbModel_Std&m)const
{
  switch(id) {
''' +''.join(cases0)+'''  default:return raw;
  }
}
} // namespace e10
'''
def host():
 src=proj/'source';modes=get('modes');new=[q for q in modes if not q['origin']]
 last=int(new[-1]['id']);assert [int(t['id'])for t in new]==list(range(506,last+1))
 load=lambda fn:(origin/'source'/fn).read_text()
 fn='Lib/CommonLib/TypeDef.h'
 v0=load(fn).replace('NJ3-Q1 - see Q1-modes.csv and NJ3-modes.csv.', 'NJ3-Q2 - see Q2-modes.csv and Q2-links.csv.').replace('NJ3_MODE 386','NJ3_MODE 508').replace('NJ3_MODE>505',f'NJ3_MODE>{last}')
 put(src/fn,v0)
 fn='Lib/CommonLib/CommonDef.h';s=load(fn).replace('limit=505','limit='+str(last))
 def append(s,token,vals,sep=','):
  j=s.index('};',s.index(token));return s[:j].rstrip()+sep+sep.join(vals)+'\n'+s[j:]
 s=append(s,'uint16_t ids[limit+1]',[q['sps']for q in new])
 s=append(s,'uint8_t familyRoute[limit+1]',[' {'+','.join(map(str,layout if q['scope']=='1'else [0]*20+[1]))+'}' for q in new],',\n')
 s=append(s,'unsigned providers[limit+1]',[str(8+4*int(q['trail']))for q in new])
 s=append(s,'uint32_t qFlags[limit-454]',['0x%05Xu'%(bitmask(active)if q['scope']!='0'else (1<<6|1<<14))for q in new],',\n ')
 extra='''// Q2: 0 bypass, 1 retained R1, 2 and above select a frozen replacement.
inline constexpr uint8_t taskBank[limit-505][8]={
'''+',\n'.join('  {'+q['arms'].replace(' ',',')+'}'for q in new)+'''
};
inline unsigned qTwoTask(unsigned g,unsigned c) {
  return g==6?'''+taskexpr[2]+':4+'+taskexpr[3]+''';
}
'''
 s=replace(s,'inline bool useFrozen(unsigned m,unsigned g)',extra+'inline bool useFrozen(unsigned m,unsigned g)')
 put(src/fn,s)
 fn='Lib/CommonLib/Contexts.h';s=load(fn)
 s=replace(s,'  unsigned njThirty(unsigned item,','  unsigned qTwo(unsigned id,unsigned c,unsigned raw,const BinProbModel_Std&m)const;\n  unsigned njThirty(unsigned item,')
 s=replace(s,'    if(selected==1)return useFrozen(mode,g)?additive(g,c,raw,m):raw;', '''    if(selected==1){
      if(!useFrozen(mode,g))return raw;
      if(mode>=506 && (g==6 || g==14)){
        const unsigned task=qTwoTask(g,c);
        const unsigned which=taskBank[mode-506][task];
        if(!which)return raw;
        if(which!=1)return qTwo(4*which+(task&3u),c,raw,m);
      }
      return additive(g,c,raw,m);
    }''')
 put(src/fn,s)
 put(src/'Lib/CommonLib/E10Models.inl',inl[:inl.rindex('#endif')]+body()+'#endif\n')
 for fn in ['App/EncoderApp/encmain.cpp','Lib/DecoderLib/VLCReader.cpp','Lib/EncoderLib/VLCWriter.cpp']:
  put(src/fn,load(fn).replace('NJ3-Q1','NJ3-Q2'))
 changed=[]
 for f in sorted(src.rglob('*')):
  if not f.is_file():continue
  r=f.relative_to(proj);v=sha(origin/r);u=sha(f)
  if u!=v:changed.append(dict(file=str(r),before=v,after=u))
 assert len(changed)==7;write(tables/'changes.csv',changed)
 log('ready',last,sha(src/'Lib/CommonLib/E10Models.inl'))
if __name__=='__main__':host()

