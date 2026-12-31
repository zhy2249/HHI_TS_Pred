from reprice import *
def testrows():
 cand=rows(tables/'replay.csv');q=rows(meta/'catalog.csv')
 assert len(q)==16 and len(cand)==288
 all={}
 for r in q:
  k=r['case'];t=cases[k]
  assert r['source']==sha(t['file'])==t['sha256']
  seq='cfg/per-sequence/'+r['sequence']+'.cfg';cfg='cfg/encoder_'+('lowdelay' if r['config']=='LB' else'randomaccess')+'_nx2High.cfg'
  assert sha(proj/seq)==r['seq_sha'] and sha(proj/cfg)==r['config_sha']
  fn=Path.home()/'videos'/('classC' if r['sequence']=='BQMall'else'classE')/re.search(r'^InputFile\s*:\s*(\S+)',(proj/seq).read_text(),re.M)[1]
  frame=int(r['w'])*int(r['h'])*3//2
  with fn.open('rb')as fp:
   fp.seek(int(r['start'])*frame)
   assert hashlib.sha256(fp.read(int(r['frames'])*frame)).hexdigest()==r['raw']
  all[k]=[dict(case=k,method='Current',cfg=t['config'],seq=t['seq'],frames=t['frames'],qp=t['qp'],scope=-1,group=0,sps='none',stream=t['sha256'],bits=count(Path(t['file']).read_bytes()),bytes=Path(t['file']).stat().st_size)]+[c for c in cand if c['case']==k]
  assert len(all[k])==19
 return all
def getfile(k,me):return Path(cases[k]['file'])if me=='Current'else root/'replay/test'/k/(me+'.bin')
def verify_one(r,core):
 k=r['case'];me=r['method'];app=root/'bin'/me/'DecoderApp';target=root/'tests/decode'/k/me
 src=getfile(k,me)
 assert sha(src)==r['stream'] and count(src.read_bytes())==int(r['bits'])
 if (target/'done.json').exists():
  o=rd(target/'done.json');assert o['binary']==sha(app)and o['stream']==r['stream']
  return o
 cmd=[app,'-b',src,'-o','rec.yuv','--OutputBitDepth=10','--SEIDecodedPictureHash=1']
 res=run(cmd,target,'native',core)
 text=(target/'native.log').read_text(errors='replace')
 md5=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)
 assert md5==cases[k]['md5'],(k,me,len(md5))
 if me!='Current':
  assert 'EXPERIMENT: E10-M1-ST1' in text and 'run='+me+' 'in text and 'identity='+r['sps'].upper().replace('0X','0x') in text
 raw=target/'rec.yuv'
 assert raw.stat().st_size==int(r['frames'])*3*(832*480 if r['seq']=='BQMall'else 1280*720)
 recon=sha(raw)
 if me!='Current':
  b=rd(target.parent/'Current'/'done.json')
  assert b['recon']==recon
 o=dict(case=k,method=me,stream=sha(src),binary=sha(app),recon=recon,md5=len(md5),log=sha(target/'native.log'),**res)
 put(target/'done.json',o)
 raw.unlink()
 return o
def verify_all():
 all=testrows()
 errors=[]
 def lane(idx):
  k0=list(all)[idx]
  for k in list(all)[idx::2]:
   for r in all[k]:
    try:
     x=verify_one(r,idx*4+2)
     log('passed',k,r['method'],x['md5'],x['kib'])
    except Exception as exc:
     log('failed',k,r['method'],str(exc)[:200]);errors.append((k,r['method']))
 with cf.ThreadPoolExecutor(2)as pool:list(pool.map(lane,[0,1]))
 assert not errors,errors
 records=[rd(root/'tests/decode'/k/r['method']/'done.json')for k in all for r in all[k]]
 write(tables/'decoded.csv',records)
 log('finished',len(records),sum(int(z['md5'])for z in records))
if __name__=='__main__':verify_all()
