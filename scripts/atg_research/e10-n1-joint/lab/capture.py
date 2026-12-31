from data import *
ob=root/'bin/Observe';build0=origin/'build/vscode-r/source'
def build():
 src=X/'holdout/compile';dest=root/'work/compile';dest.mkdir(exist_ok=True,parents=True)
 s=(src/'E10Models.inl').read_text()
 s='uint8_t keysN1[82];\n'+s
 for j in range(40):
  a0=address[j]
  s=replace(s,f'weights[{j}][{a0}]',f'weights[{j}][keysN1[{j%20}]=uint8_t({a0})]')
 s=replace(s,'unsigned v=coeff[i][x&31];','if(i<48)keysN1[20+(i<32?i:i-32)]=uint8_t(x);\n  unsigned v=coeff[i][x&31];')
 s=replace(s,'unsigned v = joint[table][addr & 31];','if(table<56)keysN1[52+(table<30?table:table-30)]=uint8_t(addr);\n  unsigned v = joint[table][addr & 31];')
 put(dest/'E10Models.inl',s);objects=[]
 for code,area in [('Contexts','CommonLib'),('BinDecoder','DecoderLib'),('VLCReader','DecoderLib')]:
  args=sum((shlex.split(v.split(' = ')[1])for v in (build0/'Lib'/area/'CMakeFiles'/(area+'.dir')/'flags.make').read_text().splitlines()if v.startswith('CXX_')),[])
  txt=(src/(code+'.cpp')).read_text()
  if code=='BinDecoder':
   x=txt.index('  extern int fd2raw;');y=txt.index('  uint32_t lpsRange',x)
   txt=txt[:x]+'''  extern uint8_t keysN1[82];
  unsigned val1=raw,val2=raw,val3=raw;
  const unsigned saved=path.mode;
  if(ctxId<25){
    std::fill_n(keysN1,82,uint8_t(255));
    path.mode=1; val1=path.run(ctxId,raw,probModel);
    path.mode=17;val3=path.run(ctxId,raw,probModel);
    path.mode=9; val2=path.run(ctxId,raw,probModel);path.mode=saved;
  }else path.slot=-1;
'''+txt[y:]
   x=txt.index('  struct Item {uint16_t c,r,val[3]');y=txt.index('  path.advance(ctxId,raw,val2,bin);',x)
   txt=txt[:x]+'''  if(ctxId<25){
    struct Item{uint16_t code,raw,row[3];uint8_t a[82];};
    static_assert(sizeof(Item)==92,"wire");
    static FILE*fp=fopen("n1.dat","wb");
    Item z{uint16_t(ctxId+2048*bin),uint16_t(raw),{uint16_t(val1),uint16_t(val2),uint16_t(val3)},{}};
    std::copy_n(keysN1,82,z.a);if(!fp||fwrite(&z,sizeof(z),1,fp)!=1||path.slot>=0)std::abort();
  }
'''+txt[y:]
  f=dest/(code+'.cpp');put(f,txt);o=f.with_suffix('.o')
  subprocess.run(['g++','-I'+str(dest),'-I'+str(lib/area),*args,'-c',f,'-o',o],check=True);objects.append(str(o))
 dr=build0/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
 j=args.index('-o');args[j+1]=str(ob);args[j:j]=objects
 subprocess.run(args,cwd=dr,check=True)
def one(k,pin):
 src,md,ev=sourcepaths(k);test=k in tests
 f=path(k);file=f/'n1.dat';stamp=f/'audit.json'
 meta1=tests[k]if test else W0[k]
 if stamp.exists():
  old=rd(stamp);assert sha(file)==old['data']and old['observer']==sha(ob);return old
 assert sha(src)==(meta1['source']if test else meta1['sha256'])
 status=run([ob,'-b',src,'--SEIDecodedPictureHash=1'],f,'read',pin)
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(f/'read.log').read_text())==md
 m=matrix(k);c=m['code']%2048;evs=[int(np.sum((c>=a)&(c<b)))for a,b in [(0,10),(10,16),(16,21),(21,25)]]
 assert len(m)==sum(evs)
 if test:
  assert sha(ev)==meta1['trace']and sha(banks(k))==meta1['banks']
  b0=np.memmap(banks(k),mode='r',dtype='<u2').reshape(-1,7)
  a=b0[(b0[:,0]&2047)<25]
  assert len(a)==len(m)and np.all(a[:,0]==m['code']) and np.all(a[:,1]==m['raw']) and np.all(a[:,2:5]==m['ref']),(k,len(a),len(m),np.sum(a[:,2:5]!=m['ref'],axis=0))
  assert np.array_equal(np.fromfile(Y/'work'/k/'sf.dat',dtype='u1').reshape(-1,82),m['adr'][c<10])
  role=meta1['window']
 else:
  role='screen'if int(k[:2])not in(2,8,12,17,25,28)else'bvi_check'
 for g in [0,1]:
  z=m['adr'][((c>=10)==bool(g))];x=16>>g
  assert (z[:,52:52+(26 if g else 30)]<64).all()and (z[:,20:20+x]<64).all()
  for i,j in ((0,20),(20+x,20+2*x)):assert np.all((z[:,i:j]<64).all(1)|(z[:,i:j]==255).all(1))
 r=dict(case=k,role=role,seq=meta1['seq'],cfg=meta1['cfg']if test else meta1['config'],frames=len(md),qp=meta1['qp'],events=len(m),**dict(zip(roles,evs)),source=sha(src),data=sha(file),observer=sha(ob),kib=status['kib'])
 put(stamp,r);log(k,*evs);cold(file);return r
def stage(K,name,n):
 def lane(i):return [one(k,i*2)for k in list(K)[i::n]]
 with cf.ThreadPoolExecutor(n)as th:r=sum(th.map(lane,range(n)),[])
 write(tables/(name+'.csv'),r)
if __name__=='__main__':
 if not ob.is_file():build()
 stage(tests,'capture',3)
 stage(W0,'bvi',3)
