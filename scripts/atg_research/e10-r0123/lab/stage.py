from core import *
ab=p/'e10-ma1';n1=p/'e10-n1';nx=p/'e10-n65423'
collect=p/'atg-training/HHI_TS_pred/runs/atg_training/seed'
arch=Path(os.environ['BVI']).parent/'CMT_IO_09'
cases=rd(meta/'inputs.json');bvi=rd(meta/'bvi.json')
fit={k:t for k,t in cases.items()if t['role']=='fit'}
inputs={**fit,**bvi}
assert len(fit)==32 and len(bvi)==137
impl={int(v['group']):v['app']for v in rows(ab/'tables/trace_fit.csv')}
def one(g,idx,k,cpu,old):
 t=inputs[k];source=Path(t['file']);tmp=root/'packed'/str(g)/k;tmp.mkdir(parents=True,exist_ok=True)
 sid=tmp/'done.json';dst=tmp/'out.cmt';application=collect/str(g)/'CabacModelCollect'
 if sid.exists():
  v=rd(sid);assert v['stream']==t['sha256'] and v['binary']==impl[g];return v
 if k in fit:
  src=ab/'traces'/str(g)/(k+'.cmt')
  assert sha(src)==rd(src.with_suffix('.json'))['hash'];method='MA1'
 elif t['sha256']in old:
  src=old[t['sha256']]/f'g{g}.cmt';method='existing_CMT'
 else:
  src=dst;method='fresh_read'
  r=run([application,'-b',source,'-o',dst],tmp,'read',cpu)
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(tmp/'read.log').read_text())==t['md5'],(g,k)
 usage=run([root/'bin/compress',g,src,tmp,idx+2307901,t['frames']],tmp,'unpack',cpu)
 stats0=rows(tmp/'unpack.log');assert stats0
 h=hashlib.sha256()
 for item in stats0:h.update(bytes.fromhex(sha(tmp/(item['first']+'.dat'))))
 stamp=dict(group=g,case=k,corpus='legacy' if k in fit else'bvi',cfg=t['config'],origin=method,stream=t['sha256'],binary=impl[g],cmt=sha(src),samples=h.hexdigest(),active=stats0[0]['active'],kept=sum(int(t['kept'])for t in stats0),regular=stats0[0]['regular'],frames=stats0[0]['frames'])
 put(sid,stamp)
 if src==dst:dst.unlink()
 return stamp
if __name__=='__main__':
 prev={sha(d0/'cur.bin'):d0 for d0 in arch.iterdir()if (d0/'cur.bin').is_file()}
 for g in impl:assert sha(collect/str(g)/'CabacModelCollect')==impl[g]
 for k,t in inputs.items():assert sha(t['file'])==t['sha256']
 for g in (3,2,1):
  for source in [fit,bvi]:
   def worker(i):
    for idx,k in list(enumerate(source))[i::2]:
     u=one(g,idx,k,2+4*i,prev)
     if idx%10==0 or idx+1==len(source):log('ready',g,idx+1,len(source),k,u['origin'])
   with cf.ThreadPoolExecutor(2)as pool:list(pool.map(worker,(0,1)))
   out=[];audit=[]
   for k,t in source.items():
    base=root/'packed'/str(g)/k;u=rd(base/'done.json');audit.append(u)
    for r in rows(base/'unpack.log'):out.append(dict(case=k,group=g,cfg=t['config'],**r))
   tag0=f'{u["corpus"]}{g}'
   write(tables/f'addresses_{tag0}.csv',out)
   write(tables/f'collect_{tag0}.csv',audit)
   log(tag0,sum(int(q['active'])for q in audit),sum(int(q['kept'])for q in audit))

