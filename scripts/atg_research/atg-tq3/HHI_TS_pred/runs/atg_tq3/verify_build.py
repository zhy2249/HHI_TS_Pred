from price_run import *
def work(label):
  path=R/label/'test';path.mkdir(exist_ok=True,parents=True)
  proj=path.parent/'HHI'
  binary=proj/'bin/release'
  k=keys[1];app=binary/'EncoderApp';d=binary/'DecoderApp'
  cmd=args(k,app,path,proj)
  z=dict(label=label,case=k,cmd=cmd,app=sha(app),decoder=sha(d))
  plan=path/'plan.json'
  if plan.exists():assert jsonfile(plan)==z
  else:plan.write_text(json.dumps(z,indent=1))
  if not (path/'stream.bin').exists():
    with open(path/'enc.log','wb') as f:subprocess.run(cmd,cwd=path,stdout=f,stderr=subprocess.STDOUT,check=True)
  expect=R/('price'if label=='off'else'inter')/k
  stream=expect/('stream.bin' if label=='off' else 'new.bin')
  y=expect/('enc.yuv' if label=='off' else'encoded.yuv')
  assert sha(stream)==sha(path/'stream.bin')and sha(y)==sha(path/'enc.yuv')
  cmd=[str(d),'-b',str(stream),'-o',str(path/'out.yuv'),'--OutputBitDepth=10']
  with open(path/'dec.log','wb')as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,cwd=path,check=True)
  assert sha(y)==sha(path/'out.yuv')
  dec=(path/'dec.log').read_text(errors='replace')
  assert dec.count('(OK)')==3 and ('TQ3-R2 decoder' in dec)==(label=='clean')
  z.update(test=sha(stream),reconstruction=sha(y),md5count=3)
  if label=='clean':
    q=binary/'DecoderAnalyserApp'
    c=subprocess.run([q,'-b',stream],cwd=path,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (path/'analyser.log').write_bytes(c.stdout)
    assert c.returncode==0 and c.stdout.count(b'(OK)')==3
    z['analyser']=sha(q)
  (path/'receipt.json').write_text(json.dumps(z,indent=1));print(label,'pass')
if __name__=='__main__':work(sys.argv[1])
