from compile16 import *
from make13 import stamp
def gen():
 z=(lab16/'extended16.hpp').read_text()
 z=z[:z.index(' int token=')] + ''' int token=0,amount=0,residue=0;
 static inline int mergeRow(int u,int step){
  if(abs(step)<=48)return code3(u,step);
  int sign=step<0;
  const auto&a=e10::oddsRatio[sign?step+96:step];
  unsigned v=(2*u+1)*a.num,w=(1023-2*u)*a.den;
  if(sign)w*=8;else v*=8;
  return int((uint64_t(v)<<9)/(v+w));
 }
''' +z[z.index(' inline const ArcRecord'):]
 z=z.replace('  fine=clamp','  int fine=clamp')
 z=z[:z.index('  delta=clamp')]+'''  int tail=abs(total)<48?fine:0,delta=clamp(total,-48,48);
  if(role==37){residue=tail;return row=code3(word.r,delta);}
  int z0=amount*4096+delta*16384+tail;
  int nearest=(z0+8192)>>14;residue=z0-nearest*16384;
  return row=mergeRow(e.u,nearest);
'''+z[z.index(' }\n inline void commit(int y){'):]
 z=z[:z.index('  if(q==512||')]+'''  return project11(q,step);
'''+z[z.index(' }\n int query(const Event&e,const Side&s){'):]
 z=z.replace('  Base::amount=clamp(Base::amount,-192,192);Base::first=(Base::amount+2)>>2;','')
 z=z.replace('namespace edge7 {','namespace fold16 {\nusing namespace edge7;')
 put(lab16/'sum16.hpp',z)
 raw=(lab15/'decoder15.cpp').read_text()
 a=raw.index('using Large=');b=raw.index('static node5::Position')
 raw=raw[:a]+'''using Decoder=fold16::Arc<LITE16>;
static unique_ptr<Decoder> model;
'''+raw[b:]
 raw=raw[:raw.index(' if(id!=0xd68f')]+''' if(id!=CODE16)throw runtime_error("nonmatching D6-16 model");
 model=make_unique<Decoder>();model->prepare(".",BASE16,P8_CHECK,Q4_CHECK,S8_CHECK);
'''+raw[raw.index(' current=id;'):]
 raw=sub(raw,('arc15.hpp','sum16.hpp'),('if(m8)m8->enter(q);else m4->enter(q);','if(model)model->enter(q);'),('if(m8)m8->reset();else m4->reset();','model->reset();'),(' if(m8){if(fresh){m8->edge.begin<0>(pending,m8->map);fresh=false;}return m8->query(curr,s);}\n',''),('m4->','model->'),('if(m8)sign12.feed(*m8);else sign12.feed(*m4);','sign12.feed(*model);'),('if(m8)m8->commit(y);else model->commit(y);','model->commit(y);'),('t.c=c;t.u=u;t.r=r;', '''t.c=c;t.u=u;
 model->amount=r>=4096?int(r)-32768:0;
 t.r=e10::oddsRow(u,(model->amount+194)>>2);'''),('D6-15','D6-16'))
 put(lab16/'decoder16.cpp',raw)
def props(tag,host):
 code=vers[tag][2];lite=tag=='Sum384'
 out=work16/tag;out.mkdir(exist_ok=True)
 src=(work15/'Stage15VLC.cpp').read_text().replace('D6-15','D6-16').replace('(uiCode!=0xD68F&&uiCode!=0xD65F)',f'(uiCode!=0x{code:04X})').replace('stage2::current==0xD68F?"Arc512":"Arc384"','"'+tag+'"').replace('base=567','base=joint')
 put(out/'Stage16VLC.cpp',src)
 common=host/'source/Lib/CommonLib';dec=host/'source/Lib/DecoderLib';cfg=host/'build/vscode-r/source'
 put(out/'Ctx.cpp',(common/'Contexts.cpp').read_text().replace('"E10Models.inl"','"'+tag+'.inl"'))
 includes=['g++',*['-I'+str(f)for f in [lab16,lab15,lab14,lab,lab13,lab12,lab11,lab10,lab9,lab8,root/'path7/lab',root/'path6/lab',root/'path5/lab',root/'path4/lab',root/'path3/lab',root/'path2/lab']]]
 if os.getenv('D6_BUILD_PATH'):includes+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 opts=[f'-DCODE16={code}','-DLITE16='+str(int(lite)),'-DBASE16='+stamp(work15/('Arc384.dat'if lite else 'Arc512.dat')),'-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DS8_CHECK='+stamp(work11/'S00_8.dat')]
 def cpp(q):return sum([shlex.split(v.split(' = ')[1])for v in (cfg/f'Lib/{q}/CMakeFiles/{q}.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 return includes,opts,cpp,common,dec,cfg,out
def build(tag,host,observe=False):
 includes,opts,cpp,common,dec,cfg,out=props(tag,host)
 objs=[]
 for src,flags in [(out/'Ctx.cpp',['-I'+str(common),*cpp('CommonLib')]),(lab16/'decoder16.cpp',['-O3','-std=c++17','-march=native',*opts]),(out/'Stage16VLC.cpp',['-I'+str(dec),*cpp('DecoderLib')])]:
  o=out/(src.stem+'.o')
  subprocess.run(includes+flags+['-c',src,'-o',o],check=True);objs.append(o)
 objs+= [work15/'obj/TagNode.o',work15/'obj/StageBin.o']
 dr=cfg/'App/DecoderApp';cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
 exe=work16/('Read16'+tag)
 i=cmd.index('-o');cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 for dest in [exe,*objs[:3]]:
  with dest.open('rb')as fh:os.fsync(fh.fileno())
 print(tag,sha(exe),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='gen':gen()
 else:build(sys.argv[1],Path(sys.argv[2]).resolve()if len(sys.argv)>2 else hh)
