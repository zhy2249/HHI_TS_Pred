from node5 import *
import tempfile
def renew():
 out=[]
 for v in take('nodes_check'):
  i=v['i'];h=wk/'nodes'/i.zfill(3);x=co[i]
  assert v['app']==sha(exe) and sha(h/'node.data')==v['node']
  if (h/'read.log').is_file() and sha(h/'read.log')==v['log']:continue
  z=sources[x['source']];f=Path(z['file']);assert 'BVI-DVC'in f.parts and 'Bitstreams'in f.parts and z['role']=='bvi'and x['part']=='check'and sha(f)==x['source']
  lf=h/'recapture.log'
  if not lf.exists():
   with tempfile.TemporaryDirectory(dir=h)as tmp:
    d=Path(tmp)
    q=get(i,d,x,f,z['md5'],d5/'bvi'/i.zfill(3)/'sample.rich')
    assert q['node']==v['node'] and all(str(q[k])==v[k]for k in ['src','events','frames','nodes','active'])
    put(lf,(d/'read.log').read_text())
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',lf.read_text())==z['md5']
  out.append(dict(i=i,frames=v['frames'],original=v['log'],recapture=sha(lf),node=v['node']))
  print(i,'checked',flush=True)
 if out:export('restored',out)
if __name__=='__main__':renew()
