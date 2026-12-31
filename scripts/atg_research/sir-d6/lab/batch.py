from collect import *
import concurrent.futures as cf
body=work/'bvi'
sources=json.loads((p/'e10-r0123/metadata/bvi.json').read_text())
byhash={v['sha256']:v for v in sources.values()}
assert len(byhash)==137
def one(r):
 v=byhash[r['source']];i=int(r['i']);dir0=body/f'{i:03d}';dir0.mkdir(exist_ok=True,parents=True)
 stamp=dir0/'verified.json';new=dir0/'fields.bin';h=dir0/'run.log';ref=d5/'bvi'/f'{i:03d}'/'sample.rich'
 conf=dict(i=i,part=r['part'],bits=r['bits'],source=r['source'],rich=r['rich'],reader=sha(exe),align=sha(work/'align'))
 if stamp.exists():
  z=json.loads(stamp.read_text());assert all(z[x]==v0 for x,v0 in conf.items()) and sha(new)==z['aux'] and sha(h)==z['log'];return z
 f=Path(v['file'])
 assert 'BVI-DVC'in f.parts and 'Bitstreams'in f.parts and f.suffix=='.bin' and v['role']=='bvi' and sha(f)==r['source']
 assert v['seq']==r['seq'] and v['config']==r['cfg'] and v['frames']==int(r['frames']) and sha(ref)==r['rich']
 with h.open('w') as out:
  subprocess.run([exe,'-b',f,'--SEIDecodedPictureHash=1'],cwd=dir0,stdout=out,stderr=subprocess.STDOUT,check=True)
  out.flush();os.fsync(out.fileno())
 assert sha(f)==r['source']
 hashes=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',h.read_text())
 assert hashes==v['md5'] and len(hashes)==int(r['frames'])
 step=subprocess.check_output([work/'align',ref,r['regular'],r['ep']],cwd=dir0,text=True).split()
 assert len(step)==8 and int(step[5])==len(hashes)
 n=int(r['regular'])+int(r['ep']);assert new.stat().st_size==24*n
 z=dict(**conf,**dict(zip('ctu cu last plane cg frames reg_no_site ep_no_site'.split(),map(int,step))),n=n,aux=sha(new),log=sha(h))
 with new.open('rb')as fd:os.fsync(fd.fileno());os.posix_fadvise(fd.fileno(),0,0,os.POSIX_FADV_DONTNEED)
 with ref.open('rb')as fd:os.posix_fadvise(fd.fileno(),0,0,os.POSIX_FADV_DONTNEED)
 put(stamp,json.dumps(z));fd=os.open(dir0,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
 (dir0/'aux.tmp').unlink();return z
def batch(part,n):
 assert part in ('train','select')
 records=[x for x in load('cohort')if x['part']==part][:n];z=[]
 with cf.ThreadPoolExecutor(max_workers=2)as pool:
  for row in pool.map(one,records):
   print(row['i'],row['frames'],row['n'],row['reg_no_site'],row['ep_no_site'],flush=True);z.append(row)
   if len(z)%8==0:save('partial_'+part,z)
 save('aux_'+part,z)
 print('verified',len(z),*[sum(x[k]for x in z) for k in ['frames','n','ctu','cu','cg','reg_no_site','ep_no_site']])
if __name__=='__main__':batch(sys.argv[1],int(sys.argv[2]))
