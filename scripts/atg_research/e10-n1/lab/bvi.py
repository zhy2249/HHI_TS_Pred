from core import *
from capture import one
from capture import info
bdir=Path(os.environ['BVI']);kitdir=Path(os.environ['BR'])/'kit'
def check():
 binary=sha(kitdir/'Current')
 kits={cfg:sha(kitdir/(cfg+'.cfg'))for cfg in ('LB','RA')}
 assert binary=='9722bfadc20fd14973265d9fd69b35f84c322fffe55dec3082e2a78835b4e93c'
 assert all(kits[t['config']]==t['config_sha']for t in rows(meta/'catalog.csv'))
 allowed={x['key']:x for x in rows(bdir/'plan_4qp_max1920.csv')}
 src={};out={};index=[]
 for f in sorted(bdir.glob('*_HIGH/*/done.json')):
  d=rd(f);j=d['job'];k=j['key'];cfg=j['mode']
  if k not in allowed:continue
  assert k==f.parent.name and all(str(j[t])==v for t,v in allowed[k].items())
  video=Path(j['video']);bin0=f.parent/(k+'.bin');lf=f.parent/'enc.log'
  assert video.parent==Path.home()/'videos/BVI-DVC'and 'Johnny'not in k and 'BQMall'not in k
  if video not in src:
   src[video]=sha(video);log('raw',len(src),k)
  assert src[video]==j['sha256'] and sha(bin0)==d['stream']and sha(lf)==d['log']
  assert Path(d['command'][3])==kitdir/'Current' and '--SEIDecodedPictureHash=1'in d['command']
  hashes=re.findall(r'\[MD5:([0-9a-f,]+)\]',lf.read_text(errors='replace'))
  assert len(hashes)==j['frames']
  out[k]=dict(role='bvi',case=k,config=cfg,seq=video.stem,qp=j['qp'],frames=j['frames'],sha256=d['stream'],md5=hashes,file=str(bin0),log=str(lf))
  index.append(dict(case=k,title=video.stem.split('_')[0],cfg=cfg,qp=j['qp'],frames=j['frames'],width=j['width'],height=j['height'],raw=j['sha256'],stream=d['stream'],log=d['log'],encoder=binary,cfg_sha=kits[cfg],receipt=sha(f)))
 assert len(index)==137 and len(src)==29
 write(tables/'bvi_sources.csv',index);put(meta/'bvi.json',out)
 return out
if __name__=='__main__':
 jobs=check()if not(meta/'bvi.json').exists()else rd(meta/'bvi.json')
 info.update(jobs)
 def lane(i):
  for k in list(jobs)[i::2]:one(k,2+4*i)
 with cf.ThreadPoolExecutor(2)as pool:list(pool.map(lane,[0,1]))
 log('BVI verified',len(jobs))
