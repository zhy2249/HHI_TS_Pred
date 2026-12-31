from init import *
R4=P(os.environ['R4']);R10=P(os.environ['R10']);AR=P(os.environ['AR']);Z=P(os.environ['Z'])
meta=read(Z/'data/cases.csv')
words='c r fast slow first second span xEnd yEnd mask position mass occupied groupIndex'.split()
cols='phase inter channel plane kind state x y step nz group edge signs qtdepth prediction mode skip merge affine axis hx hy maxX maxY reverse rate weight zero one truth'.split()
dt=np.dtype([(k,'<u2')for k in words]+[(k,'u1')for k in cols]);assert dt.itemsize==58
loc={k:(f.with_suffix('').with_suffix('.zip'),v[0])for f in sorted(AR.glob('E104_features-0*.files.json')) for k,v in js(f).items() if k.endswith('.events')}
def load(i,fr):
 t=meta[i-6];key=t['case'];f=R4/'trace'/key/'receipt.json';o=R10/'trace'/key/'receipt.json'
 receipt=js(f);orig=js(o)
 assert receipt['source']==sha(o)and orig['input']==t['stream_sha']and receipt['frames']==int(t['frames'])
 n=str(fr)+'.events';name=f'trace/{key}/{n}';zipf,expected=loc[name]
 with zipfile.ZipFile(zipf)as z:buf=z.read(name)
 assert digest(buf)==expected==receipt['files'][n]==orig['files'][n]
 return np.frombuffer(buf,dt)
if __name__=='__main__':
 a=load(7,0);print(len(a));print(collections.Counter(a['phase']).most_common())
 b=a[(a['phase']==8)&(a['plane']==1)]
 print(len(b),collections.Counter(b['kind']).most_common(),collections.Counter(b['edge']).most_common())
 for t in a[np.where((a['phase']==8)&(a['plane']==1))[0][0]-6:][:32]:
  print(*[int(t[k])for k in 'c r phase plane kind state x y position step edge group truth'.split()])
