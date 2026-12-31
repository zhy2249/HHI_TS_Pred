from check import *
saved=P(sys.argv[1])
legacy={'old1':app('old1'),'U3p':root/'versions/U3p/DecoderApp','W1':x102/'versions/W1/DecoderApp','cur':hub.REF/'DecoderApp','A0':root/'versions/A0/DecoderApp'}
def run(name,a,b,n,correct=True,sha=None,reason=None):
 log=out/(name+'.log');image=out/(name+'.yuv')
 with log.open('wb')as f:
  proc=subprocess.run([a,'-b',b,'-o',image,'--SEIDecodedPictureHash=1','--OutputBitDepth=10','--UpscaledOutput=2'],stdout=f,stderr=f,env=hub.clean())
 txt=log.read_text(errors='replace')
 if correct:
  assert proc.returncode==0 and txt.count('(OK)')==n and hub.sha(image)==sha,(name,txt[-246:])
 else:
  assert proc.returncode and reason in txt and 'POC 'not in txt,(name,txt[-230:])
 if image.is_file(): image.unlink()
 print('accept' if correct else 'reject',name,flush=True)
def validate(group,c):
 v='g'+str(group);ver='release' if group==3 else v;t=R/'tests'/(ver+'_'+c)
 assert (t/'sha256.txt').exists()
 binfile=t/'v.bin'
 logs=[(t/f'{n}.log').read_text(errors='replace') for n in ('enc','dec')]
 n={'ra':41,'lb':2,'probe':3}[c]
 w,h={'ra':(128,128),'lb':(1920,1080),'probe':(832,480)}[c]
 assert all('Total Time:'in txt for txt in logs) and logs[1].count('(OK)')==n
 assert 'SignPred:4' in logs[0]
 md=[re.findall(r'^POC\s+(\d+).*?TId:\s+(\d+)\s+\(\s*(\w+),.*?\[MD5:([a-f0-9]{32},[a-f0-9]{32},[a-f0-9]{32})',l,re.M)for l in logs]
 assert md[0]==md[1] and len(md[1])==n and set(int(x[0]) for x in md[1])==set(range(n))
 bh=hub.sha(binfile);rec=hub.sha(t/'dec.yuv')
 assert rec==hub.sha(t/'enc.yuv') and (t/'dec.yuv').stat().st_size==3*w*h*n
 identity=(dict(g1='A211',g2='5D01',g3='B421')if c=='ra'else ids).get(v,'')
 if group:
  assert f'E10 Light group={group} model=' in logs[0]
  assert logs[1].count(f'group={group} identity=0x'+identity)==(2 if c=='ra'else 1)
 else: assert all('E10 Light' not in e for e in logs)
 if c in ('ra','lb'):
  prev=json.loads((saved/f'tests/{c}.json').read_text())
  assert rec==prev[0]['yuv'] and (group or bh==prev[0]['bin'])
  orig=list(hub.rows(previous/'verify'/(c+'.csv')))[group]
  assert orig['recon']==rec and (group==3 or orig['bitstream']==bh),(v,c,orig['bitstream'],bh)
  run(c+'_'+v+'_matching',app(v),binfile,n,sha=rec)
 if c=='ra':
  assert (t/'from_cra.yuv').read_bytes()==(t/'dec.yuv').read_bytes()[32*128*128*3:]
  assert (t/'from_cra.log').read_text().count('(OK)')==9
  assert {int(x[1]) for x in md[1]}==set(range(6)) and sum(x[2]=='RASL' for x in md[1])==31
  assert [int(x[0])for x in md[1]if x[2]=='CRA']==[32]
 if c=='probe':
  k='lowdelay_RaceHorsesC_s224_f3_q37'
  assert hub.sha(stream(v,k))==bh,(v,bh,hub.sha(stream(v,k)))
  assert rec==checks[k]
 if group==2:run(c+'_W1',legacy['W1'],binfile,n,sha=rec)
 if group==3:
  run(c+'_old3',app('old3'),binfile,n,False,reason='E10 model mismatch')
  run(c+'_U3p',legacy['U3p'],binfile,n,False,reason='E10')
 if not group:
  run(c+'_Current',legacy['cur'],binfile,n,sha=rec)
  for g in ('g1','g2','g3'):run(c+'_cur_'+g,app(g),binfile,n,sha=rec)
 if group:
  for g in ('g0','g1','g2','g3'):
   if g!=v:run(c+'_'+v+'_wrong_'+g,app(g),binfile,n,False,reason='E10 model mismatch' if g!='g0'else 'experimental SPS flag')
  if group!=3:run(c+'_'+v+'_old3',app('old3'),binfile,n,False,reason='E10 model mismatch')
 if c in ('lb','ra'):
  home=R/('release' if group==3 else v)/'bin/release'
  run(c+'_'+v+'_analyst',home/'DecoderAnalyserApp',binfile,n,sha=rec)
  if group==3:run(c+'_'+v+'_zip',home/'DecoderApp',binfile,n,sha=rec)
 print(v,c,n,binfile.stat().st_size,bh[:8],rec[:8],flush=True)
 return dict(group=group,case=c,frames=n,md5=len(md[1]),identity=identity,bytes=binfile.stat().st_size,bitstream=bh,recon=rec,encoder=hub.sha(R/ver/'bin/release/EncoderApp'),decoder=hub.sha(app(v)))
for c in sys.argv[2:]:
 runs=[validate(i,c)for i in ([3] if c=='probe' else range(4))]
 assert len({r['recon'] for r in runs})==1
 hub.dump(out/(c+'.csv'),runs)
