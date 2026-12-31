"""Read historical numerical releases. No codec inputs."""
import zipfile,hashlib,os
from pathlib import Path as P
root=P(__file__).resolve().parents[1]
def digest(d):return hashlib.sha256(d).hexdigest()
for env,n,expect in [('B',16,'c19ac8b280974cad6b1fec0a2cddc07444cef322f68da03987dd079e5af94b3b'),('X',12,'db40aeff325640d337dca0ff3feaec0bf6e701197fcd3f82cea2eb2995e52ab7')]:
 p=P(os.environ[env])/f'TQ{n}-materials.zip';assert digest(p.read_bytes())==expect
 with zipfile.ZipFile(p)as z:
  head=f'TQ{n}/'
  for line in z.read(head+'SHA256SUMS').decode().splitlines():
   val,k=line.split('  ',1)
   if n==16:
    if not (k.startswith('data/') or k in ['lab/'+v for v in ['core.py','identity.py','pricing.py','decision.py','measures.py','train.py','loss.cpp','stamp.py','build.sh','verify.py']] or k in ['model/price.npz','model/graph0_3.npz','model/cold10_5.npz']):continue
   else:
    if not (k.startswith('data/audit')or k=='data/inputs_q.csv'):continue
   f=z.read(head+k);assert val==digest(f)
   if k=='lab/verify.py':continue
   path=root/k;path.parent.mkdir(exist_ok=True);path.write_bytes(f)
