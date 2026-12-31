from layout import *
from functools import lru_cache
comp=root/'work/observe';obs=root/'bin/Observer'
def inputs(f):
 v=['c','raw','w','h','w+h','w-h+16','lw','lh','aw','ah','lw+lh','aw+ah',
    'w+h-lw-lh+32','w+h-aw-ah+32','int(a.depth)','int(a.legal)','int(a.bt)','int(a.qt)','int(a.qp)',
    'int(a.left)','int(a.above)','int(a.channel)','int(a.inter)','int(a.skip)','int(a.mode)',
    'int(evidence.left)','int(evidence.above)','int(evidence.lm)','int(evidence.am)','int(evidence.lm==evidence.am)',
    'int(evidence.highest[0])','int(evidence.highest[1])','int(evidence.fillL)','int(evidence.fillA)',
    'int(evidence.strong[0]+evidence.strong[1])','int(evidence.pieces[0]+evidence.pieces[1])','int(evidence.thin[0])+int(evidence.thin[1])',
    'int(p.history&65535)','int((p.history>>16)&65535)','int(p.history&1)','int((p.history>>16)&1)',
    'int(p.last)','int(p.last)-r+512','int((p.history>>1)&2047)-int(c)+2048',
    'int(m.getState().first>>6)','int(m.getState().second>>6)','int(m.getStateUsed().first>>6)','int(m.getStateUsed().second>>6)',
    'int(m.getState().first>>6)-r+512','int(m.getState().second>>6)-r+512','int(m.getWinSizes())','int(m.getAdaptRateOffset(true))','int(m.getAdaptRateOffset(false))']
 for i in [0,1,2,3,5,7,10,12,13,14,15,19,20,21,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,55,59,65,67,69,72,73,74,79,82,85,91,93,96,97,98,102,105,107,109,114,115,117,119,120,121,124,125,128,131,132,133,134,135,136,137,138,139,140,141,142,143]:
  v.append(f'int(texture9[{i}])')
 if f==2:
  v+=['int(c==70||c==71)','int(c==98||c==99||c==100)','int(c==70||c==98)','int(c==71||c==100)',
      'int((a.left>>1)&1)+int((a.above>>1)&1)','int(a.left&1)+int(a.above&1)',
      'int(evidence.lm>0&&evidence.lm<=5)+int(evidence.am>0&&evidence.am<=5)','int(evidence.lm==4)+int(evidence.am==4)',
      'int(evidence.highest[0]+evidence.highest[1])','int(texture9[37])-w-h+64','int(texture9[114])-int(texture9[120])+512',
      'int(texture9[137])+w+h','int(texture9[141])-int(texture9[120])+512','int(texture9[37])+int(a.depth)','std::min(w,h)','std::max(w,h)']
 else:
  v+=['int(a.mask)','int(a.ypos)','int(a.bpos)','int(a.rpos)','int(a.ypos)+int(a.bpos)+int(a.rpos)',
      'int(a.ypos)-int(std::max(a.bpos,a.rpos))+1024','int(std::max(a.bpos,a.rpos))',
      'int(evidence.prediction)','int(evidence.hx)','int(evidence.hy)','int(evidence.hx)+int(evidence.hy)',
      'int(evidence.mx)-int(evidence.hx)+32','int(evidence.my)-int(evidence.hy)+32','int(evidence.hx)-int(evidence.hy)+32',
      'int(a.td)','int(a.merge)','int(a.affine)','int(a.ypos)+int(a.bpos>0)+int(a.rpos>0)',
      'int(a.ypos>0)+int(a.bpos>0)+int(a.rpos>0)','int(c==1220||c==1222||c==1225)',
      'int(c<1221||c==1223)','int(evidence.mx)+int(evidence.my)','int(a.ypos)-w-h+32','std::max(w,h)']
 return v
lens={f:width[f]+2*len(inputs(f))for f in groups}
def build():
 comp.mkdir(exist_ok=True,parents=True);m0=origin/'build/vscode-r/source'
 # Only the frozen original predictor is used by this observer.
 s='uint8_t nj4key[512];\n'+(X/'HHI/source/Lib/CommonLib/E10Models.inl').read_text()
 assert inl.startswith(s.split('\n',1)[1].rsplit('#endif',1)[0])
 stub='  const bool shortPath = (a.qp != 0 && a.qp <= 94);'
 op=lambda i,r:f"nj4key[{i}]=uint8_t({r['formula']});"
 h=stub+'\n  switch(g){\n';meta0=[]
 for f in groups:
  h+='  case '+str(groups[f][0])+':\n  {\n'+block(f,list(range(width[f])),op)
  for j,expr in enumerate(inputs(f)):
   assert 0<=width[f]+j*2<=510
   meta0.append(dict(f=f,idx=j,expr=expr))
   h+=f'    {{const uint16_t v0=clip(int({expr})); nj4key[{width[f]+2*j}]=uint8_t(v0);nj4key[{width[f]+2*j+1}]=uint8_t(v0>>8);}}\n'
  h+='    break;\n  }\n'
 h+='  default:break;\n  }\n'
 write(tables/'features.csv',meta0)
 s=replace(s,stub,h);put(comp/'E10Models.inl',s)
 objects=[]
 for name,lib0 in [('Contexts','CommonLib'),('BinDecoder','DecoderLib'),('VLCReader','DecoderLib')]:
  cfg=m0/'Lib'/lib0/'CMakeFiles'/(lib0+'.dir')/'flags.make'
  args=sum([shlex.split(l.split(' = ')[1])for l in cfg.read_text().splitlines()if l.startswith('CXX_')],[])
  txt=(lib/lib0/(name+'.cpp')).read_text()
  if name=='VLCReader':
   txt=replace(txt,'  if (pcSPS->m_e10Mode)\n  {','  CHECK(pcSPS->m_e10Mode,"only Current observations");\n  pcSPS->m_e10Mode=13;\n  if (pcSPS->m_e10Mode)\n  {')
  if name=='BinDecoder':
   pos0=txt.index('template<class BinProbModel> unsigned TBinDecoder')
   capture=(lab/'trace.inc').read_text().replace('"rd"','"r"').replace('CaptureNJ3','CaptureQ2').replace('buf[168]','buf[520]').replace('i<7','i<4')
   capture=re.sub(r'int len\[7\].*?;',f'int len[7]{{0,0,{lens[2]},{lens[3]},0,0,0}};',capture)
   capture=re.sub(r'static constexpr unsigned cap.*?;', 'static constexpr unsigned cap[7][4]={{},{},{18000,15000,12000,17000},{12000,12000,12000,8000}};',capture)
   txt=txt[:pos0]+capture+'\n'+txt[pos0:]
   txt=replace(txt,'  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;', '''  const unsigned row=raw;
  extern uint8_t nj4key[512];
  const unsigned c=ctxId;
  const unsigned g=e10::families[c], f=g==6?2:g==14?3:0;
  const unsigned idx=f==2?'''+taskexpr[2]+':'+taskexpr[3]+''';
  const unsigned original=f?path.additive(g,c,raw,probModel):raw;
  const unsigned flag=(path.a.inter?1:0)|((path.a.qp && path.a.qp<=94)?2:0);''')
   txt=replace(txt,'  if (path.mode) path.advance(ctxId, raw, row, bin);','  if(f){static CaptureQ2 recorder;recorder.put(f,idx,c,raw,bin,original,flag,nj4key);}\n  if (path.mode) path.advance(ctxId, raw, row, bin);')
  f=comp/(name+'.cpp');o=f.with_suffix('.o');put(f,txt)
  subprocess.run(['g++','-I'+str(comp),'-I'+str(lib/lib0),*args,'-c',f,'-o',o],check=True);objects.append(str(o))
 dr=m0/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o')
 args[i+1]=str(obs);args[i:i]=objects;subprocess.run(args,cwd=dr,check=True)
 log('collector',lens,sha(obs))
if __name__=='__main__':build()
