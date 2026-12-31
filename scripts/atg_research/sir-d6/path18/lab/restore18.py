from eighteen import *
import compact18 as out,trajectory18 as tr,basis18 as act
import tempfile,shutil
seeds=['V512.four','I256_8.map','Q16r.pack','Q16r.dat','L4.dat','M4.dat']+[k+'.stat' for k in ['v','i']]+[a+s+'.grad'for a in ['v','i']for s in ('','1','2','3','4')]
def restore():
 assert sha(pub18/'frozen.json')=='fe4df16ef7492a141fd977744511b7809e3bc1426fac9f0f0b95677d4d805eb3'
 expected=json.loads((pub18/'frozen.json').read_text())['files']
 def emit(name,buf):
  f=work18/name
  assert hashlib.sha256(buf).hexdigest()==expected[str(f.relative_to(root))]
  if f.exists():assert f.read_bytes()==buf
  else:act.dump(f,buf)
  print('recovered',name,len(buf),sha(f),flush=True)
 def compare(k,rows):
  assert tab18(k)==[{a:str(b)for a,b in u.items()}for u in rows]
 with tempfile.TemporaryDirectory(dir=work18)as temp:
  d=Path(temp)
  for name in seeds:shutil.copyfile(work18/name,d/name)
  import improve18 as imp,factor18 as fac
  for source in [tr,imp,act,fac]:
   source.work18=d;source.save18=compare
  meta=act.data()
  for k in ['v','i']:
   values=act.one(act.Parts(),act.moments(k),100,256,12,k,'A')
   assert values['sha']==tab18(k+'_models')[0]['sha']
   tr.makefit(k,5,meta)
  for u in tab18('cards'):
   card=out.combine(u['code'],5,u['name'],d)
   assert all(u[k]==str(v)for k,v in card.items())
   name=u['name']+'.bin';emit(name,(d/name).read_bytes())
  gate=(work17/'Pair17.bin').read_bytes()
  emit('Gate18.bin',b''.join(gate[i:i+2]+gate[i+3:i+36]for i in range(0,len(gate),36)))
if __name__=='__main__':restore()
