from core import *
from emit import export,cm
import shutil
def start():
 info=rd(meta/'bvi.json')
 assert len(info)==137
 idx=rows(tables/'bvi_sources.csv')
 assert {i['case']for i in idx}==set(info)
 assert sha(Path(os.environ['BR'])/'kit.sha256')=='c3ffbfbb15c058a1b22c7fb1ffbfbd56f7a595234921db43e3c951e30324402f'
 source_hashes={v['raw']for v in idx}
 cat=rows(meta/'catalog.csv')
 assert not source_hashes.intersection(x['raw']for x in cat)
 assert all(i['role']=='bvi' and all(x['sequence']not in i['seq']for x in cat)for i in info.values())
 texts=[];meta0=[]
 for k,d in info.items():
  f=root/'traces'/k/'n1.dat';ok=f.parent/'ok.json'
  end=time.time()+360
  while not ok.exists():
   assert time.time()<end,k
   time.sleep(2)
  row=rd(ok)
  assert row['trial']['src']==d['sha256'] and sha(f)==row['digest'] and row['md5']==int(d['frames'])
  assert row['trial']['binary']==sha(root/'bin/Observer')and row['length']%132==0
  texts.append('../traces/'+k+'/n1.dat '+d['config']+'\n')
  meta0.append(dict(case=k,n1=row['length']//132,trace=row['digest'],frames_ok=row['md5'],kib=row['kib']))
 write(tables/'bvi_verified.csv',meta0)
 log('events',sum(q['n1']for q in meta0),'frames',sum(q['frames_ok']for q in meta0),'kib',max(q['kib']for q in meta0))
 shutil.copytree(root/'models',root/'prior'/'models',dirs_exist_ok=True)
 put(meta/'bvi.lst',''.join(texts))
 s=(lab/'fit.cpp').read_text().replace('N=32,cap=3072','N=137,cap=768').replace('metadata/train.lst','metadata/bvi.lst').replace('nodes.size()==pos+2','int(nodes.size())==pos+2')
 put(lab/'fitb.cpp',s)
 run(['g++','-std=c++17','-O3','-Wall','-Werror','-pthread','fitb.cpp','-o','../bin/fitb'],lab,'gfitb')
 log('training',run([root/'bin/fitb'],lab,'bfit'))
 export()
 z=rd(meta/'freeze.json')
 z.update(version='N1-R2',fit=sha(meta/'bvi.lst'),trainer=sha(lab/'fitb.cpp'),sources=sha(tables/'bvi_sources.csv'),binary=sha(root/'bin/fitb'))
 put(meta/'freeze.json',z)
 for side,f in [('DecoderLib','VLCReader'),('EncoderLib','VLCWriter')]:
  p=proj/'source/Lib'/side/(f+'.cpp')
  a=p.read_text().replace('0x6e00','0x6f00').replace('0x6e20','0x6f20').replace('N1-R1','N1-R2')
  assert '0x6f00'in a and '0x6e00'not in a
  put(p,a)
 log('BVI frozen',z['tables'])
if __name__=='__main__':start()
