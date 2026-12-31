from pathlib import Path as P
import os,sys,subprocess,hashlib,re,resource,json
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old={'ra':['anchor','orig1','orig2','orig3'],'lb':['base','orig1','cmp2','orig3'],'small':[None,'orig1',None,'orig3']}
new=['final0','final1','final2','check3']
def case(v,c):return P('tests')/(v+'_'+c)
def decoder(v):return P('base' if v=='anchor' else v,'bin/release/DecoderApp')
def cross(a,c,b,expect,reason=None):
 src=case(a,c)
 label=f'{a}_{c}_with_{b}'
 l=P('diag',label+'.log')
 out=P('diag','xdec.yuv')
 n={'ra':41,'lb':2,'small':9}[c]
 with l.open('w') as f:
  p=subprocess.run([decoder(b),'-b',src/'v.bin','-o',out,'--SEIDecodedPictureHash=1','--OutputBitDepth=10','--UpscaledOutput=2'],stdout=f,stderr=subprocess.STDOUT)
 txt=l.read_text(errors='replace')
 if expect:
  assert p.returncode==0 and txt.count('(OK)')==n and H(out)==H(src/'enc.yuv'),(label,txt[-360:])
 else:
  assert p.returncode!=0 and reason in txt and '(OK)' not in txt,(label,txt[-300:])
 print('read' if expect else 'reject',label)
def scan(v,c,i,rev):
 d=case(v,c)
 n={'ra':41,'lb':2,'small':9}[c]
 size={'lb':1920*1080}.get(c,128*128)*3*n
 assert (d/'sha256.txt').is_file(), d
 assert (d/'dec.yuv').stat().st_size==size
 assert (d/'enc.yuv').read_bytes()==(d/'dec.yuv').read_bytes()
 logs=[(d/f'{prog}.log').read_text(errors='replace') for prog in ['enc','dec']]
 assert 'Total Time:' in logs[0] and 'Total Time:' in logs[1]
 assert logs[1].count('(OK)')==n
 recs=[]
 for txt in logs:
  entries=re.findall(r'^POC\s+(\d+).*?TId:\s+(\d+)\s+\(\s*(\w+),.*?\[MD5:([a-f0-9]{32},[a-f0-9]{32},[a-f0-9]{32})',txt,re.M)
  assert len(entries)==n and {int(t[0]) for t in entries}==set(range(n)),(v,c,entries[:1])
  recs.append(entries)
 assert recs[0]==recs[1],(v,c)
 if c=='ra':
  assert {int(t[1]) for t in recs[0]}==set(range(6))
  assert [int(t[0]) for t in recs[0] if t[2]=='CRA']==[32] and sum(t[2]=='RASL' for t in recs[0])==31
 if rev and i:
  ra=c=='ra' and i in (1,3)
  key='revision=%s profile=%d identity=0x%04X'%('RA1'if ra else 'A0',i+14,(0xa100 if ra else 0x6a00)+i+14)
  assert logs[1].count(key)==(2 if c=='ra' else 1),(key,logs[1][:190])
 if i==0:assert 'E10 decoder' not in logs[1]
 return dict(variant=v,group=i,video=c,frames=n,md5OK=logs[1].count('(OK)'),bytes=(d/'v.bin').stat().st_size,bin=H(d/'v.bin'),yuv=H(d/'enc.yuv'))
for c in sys.argv[1:]:
 results=[]
 for i,v in enumerate(new):
  baseline=old[c][i]
  if baseline is None:continue
  a=scan(baseline,c,i,False)
  b=scan(v,c,i,True)
  assert a['yuv']==b['yuv']==results[0]['yuv'] if results else a['yuv']==b['yuv']
  assert (a['bin']==b['bin'])==(i in (0,2) or c!='ra')
  results.extend([a,b])
  print(c,i,a['bytes'],b['bytes'],b['yuv'][:16],b['md5OK'])
  if c=='ra' and i in (1,3):
   cross(baseline,c,v,False,'E10 model mismatch')
   cross(v,c,baseline,False,'E10 model mismatch')
  else:
   cross(v,c,baseline,True)
   cross(baseline,c,v,True)
  if c=='ra' and i:
   cross(v,c,'final0',False,'experimental SPS flag 7')
   for j in [1,2,3]:
    if j!=i: cross(v,c,new[j],False,'E10 model mismatch')
  if i==0:
   for j in [1,2,3]: cross(baseline,c,new[j],True)
 P('tests',c+'.json').write_text(json.dumps(results,indent=2)+'\n')
