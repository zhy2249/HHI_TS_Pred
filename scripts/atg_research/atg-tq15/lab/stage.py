"""Copy numerical inputs already released; validate receipts. No codec inputs."""
import os,zipfile,hashlib,re
from pathlib import Path as P
root=P(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
spec=[('B14',14,'b8da8d92e0802b6387f653662c49236f79ecf60e167bbfc2adfdd9f66b697f1f',r'lab/(base|dataset|array13|ledger|wdata)\.py|data/((rows|size|paired|q|wide|errors)\d+\.npz|exact\.npy|evidence.npz|cosine.npz|(ingest|inputs|wide_inputs|inputs_q|residuals|points|costs|sources|paired).csv)'),('H',13,'910b254a0b99d8d4b1bc377327547fe5ae634ffa9efa89e8da81ff293062a17f',r'data/(orbit\d+.npz|orbit_inputs.csv|s\d+.npz|signs.csv|epq\d+.npy)')]
for k,t,h,pattern in spec:
 a=P(os.environ[k])/f'TQ{t}-materials.zip';assert sha(a.read_bytes())==h
 with zipfile.ZipFile(a)as z:
  for line in z.read(f'TQ{t}/SHA256SUMS').decode().splitlines():
   hv,name=line.split('  ',1)
   if re.fullmatch(pattern,name):
    data=z.read(f'TQ{t}/'+name);assert sha(data)==hv;(root/name).write_bytes(data)
