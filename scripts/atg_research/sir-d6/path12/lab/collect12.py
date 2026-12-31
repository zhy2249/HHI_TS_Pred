from twelve import *
import concurrent.futures as cf
prev=root/'path4';observer=prev/'work/ReadPhase';host=sha(observer)
assert host=='753ac5e75cc0ffd5fb52329741536244a870cf25dfc0df92b19f422859a77181'
def inputs(part):
 if part=='check':
  v={x['sha256']:x for x in json.loads((p/'e10-r0123/metadata/bvi.json').read_text()).values()}
  for i,x in co.items():
   if x['part']!=part:continue
   r=v[x['source']];f=Path(r['file']);assert 'BVI-DVC'in f.parts and 'Bitstreams'in f.parts and r['role']=='bvi' and r['seq']==x['seq']and x['cfg']==r['config']
   yield i,f,r['md5'],x['source'],x['frames']
 elif part=='ctc':
  s=read(root/'path2/tables/panel.csv');assert len(s)==44
  for x in s:
   i=x['cid'];base=root/'path2/work/ctc/work/bvi'/i.zfill(3)
   md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(base/'once_Current.log').read_text())
   yield i,base/'Current.bin',md,x['source'],x['frames']
 else:raise ValueError(part)
def get(part,tup):
 i,f,md,src,frames=tup;assert len(md)==int(frames)and f.suffix=='.bin'and sha(f)==src
 target=work12/('signs'if part=='check'else'ctcsigns')/i.zfill(3);target.mkdir(exist_ok=True,parents=True)
 s=target/'done.json';a=target/'phase.bin';b=target/'trace.log'
 if s.exists():
  u=json.loads(s.read_text());assert u['src']==src and u['app']==host and u['log']==sha(b)and u['raw']==sha(a)and u['i']==i and u['part']==part
  return u
 with b.open('w')as g:
  subprocess.run([observer,'-b',f,'--SEIDecodedPictureHash=1'],cwd=target,stdout=g,stderr=g,check=True)
  g.flush();os.fsync(g.fileno())
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',b.read_text())==md
 assert sha(f)==src and sha(observer)==host
 with a.open('rb')as stream:os.fsync(stream.fileno())
 assert a.stat().st_size%16==0
 r=dict(i=i,part=part,src=src,log=sha(b),raw=sha(a),app=host,n=a.stat().st_size//16,frames=frames)
 put(s,json.dumps(r));return r
def main(part):
 assert sha(pub12/'frozen.json') and part in ('check','ctc')
 if part=='ctc':
  for label in ('Axis8','Axis4'):
   r=[x for x in tab12('bvi_charges')if x['label']==label]
   assert len(r)==2 and all(float(x['vs'+label.replace('Axis','Pulse')])>0 for x in r)
 out=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for r in pool.map(lambda u:get(part,u),list(inputs(part))):
   out.append(r);print(part,len(out),r['i'],r['n'],flush=True)
 assert len(out)==(35 if part=='check'else 44);save12('sources_'+part,out)
if __name__=='__main__':main(sys.argv[1])

