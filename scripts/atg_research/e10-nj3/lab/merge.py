from native import *
runpath=root/'work/merge'
alt=runpath/'DecoderApp'
def generate():
 lib=proj/'source/Lib'; dr=runpath/'source/Lib'
 a='CommonLib/E10Models.inl';b='DecoderLib/BinDecoder.cpp'
 txt=(lib/a).read_text();audit=[]
 for off,tag in ((12,'M'),(20,'Free')):
  s=txt.index('  case '+str(off)+': // N5_final_'+tag+', task 1')
  e=txt.index('  case '+str(off+4)+':',s)
  parts=[txt[txt.index('  case '+str(i)+':',s):txt.index('  case '+str(i+1)+':',s)].splitlines()for i in range(off,off+4)]
  assert len(set(map(len,parts)))==1
  out=['  // NJ3 compact threshold path. The task controls scale and, on M, one comparison.', '  '+' '.join(f'case {i}:'for i in range(off,off+4))]
  for i,m in enumerate(zip(*parts)):
   if i==0:continue
   if len(set(m))==1:out.append(m[0]);continue
   if 'constexpr int task='in m[0]:
    out.append('    const int task=int(id&3);');continue
   sub=[re.sub(r'([12])\*nj3Byte',r'SCALE*nj3Byte',q)for q in m];assert len(set(sub))==1 and sub[0]!=m[0]
   v=[int(re.search(r'([12])\*nj3Byte',q)[1])for q in m]
   scale={(1,1,2,2):'(1+(task>=2))',(2,2,2,1):'(1+(task<3))',(1,2,2,1):'(1+(task==1||task==2))',(2,1,1,2):'(1+(task==0||task==3))'}[tuple(v)]
   for j in range(4):assert sub[0].replace('SCALE',str(v[j]))==m[j]
   out.append(sub[0].replace('SCALE',scale))
   audit.append(dict(bank=tag,idx=re.search(r'nj3Byte\[(\d+)\]',m[0])[1],scale=scale,coef=' '.join(map(str,v))))
  txt=txt[:s]+'\n'.join(out)+'\n'+txt[e:]
 put(dr/a,txt);write(tables/'merged_fields.csv',audit)
 # On the two-group modes, both filters can be decided from the existing g lookup. Apply equally to R, S and M.
 for u in ('R-45','S-45','M-45'):
  t=tab[u,];z=list(map(int,t['route'].split()))
  assert z[:10]+z[17:]==[0]*14 and len(set(z[10:13]))==len(set(z[13:17]))==1
  assert t['trace']=='0'
 src=(lib/b).read_text()
 src=replace(src,'  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;', '''  unsigned row=raw;
  // Coefficient-only joint modes, no additional table or frame state.
  if(path.mode==24 || path.mode==30 || path.mode==54)
  {
    const unsigned g=e10::families[ctxId];
    if(g==10 || g==13)
    {
      if(path.mode==24) row=path.additive(g,ctxId,raw,probModel);
      else
      {
        const unsigned task=g==13 ? unsigned(std::clamp(int(path.a.kind)-1,0,3)) :
                                    e10::fd2::partid(ctxId,0)-10;
        const unsigned bank=e10::familyRoute[path.mode][g];
        row=path.nj3(4*bank+task,g,ctxId,raw,probModel);
      }
    }
  }
  else if(path.mode) row=path.run(ctxId,raw,probModel);''')
 put(dr/b,src)
 print('aligned',len(audit))
def build():
 generate()
 src=runpath/'source/Lib';cfg=proj/'build/vscode-r/source'
 files=[]
 for g,key in [('CommonLib','Contexts'),('DecoderLib','BinDecoder')]:
  f=src/g/(key+'.cpp')
  if g=='CommonLib':f=runpath/'Contexts.cpp';shutil.copyfile(proj/'source/Lib/CommonLib/Contexts.cpp',f)
  flags=cfg/'Lib'/g/'CMakeFiles'/(g+'.dir')/'flags.make'
  cmd=sum([shlex.split(t.split(' = ')[1])for t in flags.read_text().splitlines()if t.startswith('CXX_')],[])
  ob=runpath/(key+'.o');files.append(str(ob))
  run(['g++','-I'+str(src/g),'-I'+str(proj/'source/Lib'/g),*cmd,'-c',f,'-o',ob],runpath,'build_'+key)
 for app in ['DecoderApp','EncoderApp']:
  cwd=cfg/'App'/app;args=shlex.split((cwd/('CMakeFiles/'+app+'.dir/link.txt')).read_text())
  j=args.index('-o');args[j+1]=str(runpath/app);args[j:j]=files if app=='DecoderApp'else files[:1]
  subprocess.run(args,cwd=cwd,check=True)
 # Default encoder must emit exactly the same streams as the first native check.
 for c in cfgs:
  r=root/'native/S-45'/c
  a=rd(r/'enc.cmd')[3:];a[0]=str(runpath/'EncoderApp')
  if c=='LB':
   run(a,runpath/c,'encode',10)
   for n in ['v.bin','rec.yuv']:assert sha(runpath/c/n)==sha(r/n)
  run([alt,'-b',r/'v.bin','-o','dec.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],runpath/c,'decode',10)
  assert sha(runpath/c/'dec.yuv')==sha(r/'rec.yuv')
 put(tables/'merged-build.json',dict(encoder=sha(runpath/'EncoderApp'),decoder=sha(alt),LBinput=True,LBoutput=True,RAoutput=True))
def measure():
 import native
 import random
 from clock import cores
 base=native.dec
 assert sha(alt)==rd(tables/'merged-build.json')['decoder']
 native.dec=alt
 order=list(cores)
 def lane(i):
  a=[]
  for k in order:
   if cores[k]!=i:continue
   deck=['Current','R-45','M-45','S-45']
   random.Random(197001+order.index(k)).shuffle(deck);n=0
   for r in range(7):
    turn=['S-45'] if not r else deck if r%2==1 else deck[::-1]
    for name in turn:
     t=verify(name,k,root/'clock_opt'/k,str(n),i)
     a.append(dict(block='opt',trial=n,round=r,**t));n+=1
    if r and r%2==0:deck=deck[1:]+deck[:1]
  return a
 with cf.ThreadPoolExecutor(6)as th:res=sum(th.map(lane,range(0,12,2)),[])
 write(tables/'cpu_opt.csv',res)
 import clock
 clock.stages['opt']=(6,['Current','R-45','M-45','S-45'])
 clock.summarize('opt')
 native.dec=base
def package():
 names=[str(f.relative_to(runpath))for f in sorted((runpath/'source').rglob('*'))if f.is_file()]
 assert len(names)==2
 put(runpath/'NJ3-eq.md','''# NJ3 等价实现补丁

与 NJ3-HHI.zip 配套使用。在独立副本中覆盖 source 下这两个文件后运行 `make -j`。保持模式号和对应码流。24、30、54 三个联合模式利用现有语法族号跳过未启用路径。N5 的 Free、M 两个权值组将四段阈值代码合并为同一段，通过已知任务号选择倍率。M 的阈值相关地址仍按当前任务计算。没有增加静态表。保持原来的 454 个开关。等价复测只对 24、30、54 三个模式以及默认编码小样执行。''')
 with zipfile.ZipFile(release/'NJ3-eq.zip','w',zipfile.ZIP_DEFLATED)as f:
  for s in names+['NJ3-eq.md']:f.write(runpath/s,s)
 with zipfile.ZipFile(release/'NJ3-eq.zip')as f:assert not f.testzip()
 write(tables/'equivalent.csv',[dict(file=n,original=sha(proj/n),new=sha(runpath/n),bytes=(runpath/n).stat().st_size)for n in names])
if __name__=='__main__':
 if 'gen'in sys.argv:generate()
 if 'build'in sys.argv:build()
 if 'test'in sys.argv:measure()
 if 'pack'in sys.argv:package()
