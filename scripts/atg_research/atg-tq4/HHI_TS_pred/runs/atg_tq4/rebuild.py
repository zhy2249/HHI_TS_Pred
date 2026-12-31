from price_run import *
import shutil
def check(label):
  m=R/('clean'+label)/'HHI';prog=m/'bin/release';k=keys[1]
  origin=R/('native'if label=='P1'else'unative')/k
  folder=R/('verify'+label);folder.mkdir(parents=True,exist_ok=True)
  if label=='U1':shutil.copy2(R/'plans'/k/'tq4-u1.plan',folder)
  cmd=args(k,prog/'EncoderApp',folder,m)
  receipt=dict(method=label,case=k,encoder=sha(prog/'EncoderApp'),decoder=sha(prog/'DecoderApp'),analyser=sha(prog/'DecoderAnalyserApp'))
  if not(folder/'stream.bin').exists():
    with open(folder/'encode.log','wb')as f:subprocess.run(cmd,cwd=folder,check=True,stdout=f,stderr=subprocess.STDOUT)
  assert sha(folder/'stream.bin')==sha(origin/'new.bin')and sha(folder/'enc.yuv')==sha(origin/'encoded.yuv')
  empty=folder/'separate';empty.mkdir(exist_ok=True)
  for app in ['DecoderApp','DecoderAnalyserApp']:
    y=empty/(app+'.yuv')
    with open(folder/(app+'.log'),'wb')as f:subprocess.run([prog/app,'-b',folder/'stream.bin','-o',y,'--OutputBitDepth=10'],stdout=f,stderr=subprocess.STDOUT,check=True,cwd=empty)
    assert sha(y)==sha(origin/'decoded.yuv')
    t=(folder/(app+'.log')).read_text(errors='replace')
    assert t.count('(OK)')==3
  receipt.update(same=True,reconstruction=sha(folder/'enc.yuv'),stream=sha(folder/'stream.bin'))
  (folder/'result.json').write_text(json.dumps(receipt,indent=2));print(label,'OK')
if __name__=='__main__':check(sys.argv[1])
