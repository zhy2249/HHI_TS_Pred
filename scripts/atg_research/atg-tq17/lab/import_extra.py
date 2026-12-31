from core import *
load=lambda f:json.loads(f.read_text())
F=P(os.environ['F']);A=P(os.environ['P'])/'e10-additive/HHI_TS_pred/runs/e10_add';MX=P(os.environ['MX'])
dirs={x.split()[1]:P(x.split()[3])for x in (A/'files.txt').read_text().splitlines()}
fr=[]
def parse(f):
 return re.findall(r'POC\s+(\d+) LId:\s*\d+ TId:\s*(\d+)\s*\(\s*(\w+),\s*([IBP])-SLICE, QP\s+(-?\d+)\s+\)\s+(\d+) bits',f.read_text())
for i,t in rows.items():
 k=t['case'];p=F/'anchors'/k/'done.json';m=load(p)
 assert m['stream']==t['stream_sha'] and m['source']==m['stream'] and m['rec']==t['recon_sha'] and m['bits']==int(t['whole_bits']) and m['raw']==t['raw_sha']
 if k in dirs:d=dirs[k]
 elif 'Johnny'in k:d=MX/'anchors'/k
 else:
  a=P.home()/'.codex/worktrees/ts-r85/HHI_TS_pred/runs/ts_r85/points'/k/'reference'
  d=a/load(a/'ok.json')['attempt']
 f=d/'encode.log';assert sha(f)==m['log'];z=parse(f)
 assert sorted(int(s[0])for s in z)==list(range(m['md5']))and sum(int(s[-1])for s in z)==m['bits']
 for s in z:fr.append(dict(i=i,poc=s[0],tid=s[1],nal=s[2],slice=s[3],qp=s[4],bits=s[5],log=m['log']))
write('pictures',fr,data)
q=[];frames=[]
for i,r in enumerate(read(data/'inputs_q.csv')):
 k=r['case'];d=P(os.environ['Q'])/('m1'if i<4 else 'validation')/k
 assert sha(d/'region.bin')==r['sha_region']and sha(d/'paths.csv')==r['identity_table']
 f=np.fromfile(d/'region.bin','i4');j=0;meta=[]
 while j<len(f):
  h=f[j:j+16];meta.append(h);j+=16+h[3]*h[4]*7
 a=np.stack(meta);assert j==len(f)
 m=np.load(data/f'audit{i}.npz')['meta']
 assert np.array_equal(a[m[:,0].astype(int)][:,[0,3,4,6,7,1,2]],m[:,[1,2,3,4,5,8,9]])
 np.savez_compressed(data/f'head{i}.npz',a=a)
 z=parse(d/'enc.log');print(i,len(a),len(z),sum(int(s[-1])for s in z),r['totalBits'],np.bincount(a[:,15]))
 for s in z:frames.append(dict(i=i,poc=s[0],tid=s[1],nal=s[2],slice=s[3],qp=s[4],bits=s[5],log=sha(d/'enc.log')))
 if len(z):assert sum(int(s[-1])for s in z)==int(r['totalBits'])
write('short_frames',frames,data)
