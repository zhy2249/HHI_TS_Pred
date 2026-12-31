from twentyeight import *
from statistics import median
names=['Current','567','Joint27','Raw28']
ids=['30','62','35','66']
methods=[65535,567,0xd6f0]
def prep(i):
 from charge21 import source,payload,signal,count
 a=co[i];n=i.zfill(3);item=source[a['source']];src=Path(item['file'])
 assert a['part']=='select'and sha(src)==a['source']and 'BVI-DVC'in src.parts and item['role']=='bvi'
 h=work28/'rawdev'/n;h.mkdir(exist_ok=True,parents=True);stem=h/'code'
 with (h/'write.log').open('w')as lg:subprocess.run([work28/'path28',i,root,stem,'unused','unused',work16/'keys'/n,'work/select.txt'],check=True,cwd=root,stdout=lg,stderr=lg)
 points={65535:'Current',567:'567',0xd6f0:'Raw28'}
 x=src.read_bytes();b=stem.with_suffix('.pack')
 files={};logs=[]
 for row,(k,body) in zip(read(stem.with_suffix('.csv')),payload(x,b,methods,int(a['frames'])),strict=True):
  assert k==int(row['id'])and row['converted']=='0'
  ref,=[q for q in tab28('pilot')if q['i']==i and q['id']=={65535:'-3',567:'-2',0xd6f0:'27'}[k]and q['coarse']==str(int(k==0xd6f0))]
  assert ref['digest']==row['digest']and ref['payload']==row['payload']
  if k==65535:assert body==x
  enc=body if k==65535 else signal(body,0xb13e if k==567 else k)
  t=points[k];p=h/(t+'.bin');p.write_bytes(enc);files[t]=p
  logs.append(dict(i=i,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],n=a['frames'],model=t,stream=sha(p),payload=row['payload'],digest=row['digest'],charged=count(enc)))
 b.unlink()
 files['Joint27']=work27/'dev'/n/'Joint27.bin'
 r,=[q for q in tab27('pre')if q['i']==i and q['label']=='Joint27']
 assert r['stream']==sha(files['Joint27'])
 return files,logs
def main():
 from charge21 import source
 from ctc27 import decoders,run_log,cf
 files={};log=[]
 for i in ids:
  files[i],ls=prep(i);log.extend(ls)
 save28('raw_check',log)
 apps={m:(work28/'Raw28/ReadRaw28' if m=='Raw28' else decoders[m])for m in names}
 def lane(cfg,core):
  runs=[]
  for i in ids:
   a=co[i];n=i.zfill(3);h=work28/'rawdev'/n;t=source[a['source']]
   if a['cfg']!=cfg:continue
   for r in range(5):
    order=names if not r else [names[(r-1+k)%4]for k in (0,1,3,2)]
    if core==6:order=order[::-1]
    for j,m in enumerate(order):
     f=files[i][m];p=apps[m];lg=h/f'r{r}_{m}.log'
     id0=dict(i=i,cfg=cfg,seq=a['seq'],qp=a['qp'],frames=a['frames'],role=m,core=core,cycle=r,order=j,app=sha(p),stream=sha(f))
     marker=lg.with_suffix('.json')
     if marker.exists():
      rec=json.loads(marker.read_text());assert all(rec[k]==v for k,v in id0.items())and sha(lg)==rec['log']
     else:
      u=run_log(['taskset','-c',str(core),p,'-b',f,'--SEIDecodedPictureHash=1'],root,lg)
      rec=dict(**id0,**u,log=sha(lg))
     text=lg.read_text();md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)
     assert md==t['md5']and len(md)==int(a['frames'])
     if m=='Raw28':assert 'mode=Raw28 identity=0xD6F0' in text and 'EP=batch'in text
     rec.update(checked=len(md));runs.append(rec)
     if not marker.exists():put(marker,json.dumps(rec))
    print(i,r,*[m['role']+'='+str(round(m['cpu'],4))for m in runs[-4:]],flush=True)
  return runs
 with cf.ThreadPoolExecutor(2)as pool:
  futures=[pool.submit(lane,c,k)for c,k in [('LB',2),('RA',6)]]
  a=sum((j.result()for j in futures),[])
 save28('raw_time',a);report28()
def report28(save=True):
 z=tab28('raw_time');assert len(z)==80
 assert all(v['checked']==v['frames']for v in z)
 points=[]
 for i in ids:
  def sec(n):
   v=[x for x in z if x['role']==n and x['cycle']!='0'and x['i']==i]
   assert sorted(int(x['order'])for x in v)==list(range(4))
   return median(float(x['cpu'])for x in v)
  row=dict(i=i,cfg=co[i]['cfg'],seq=co[i]['seq'],qp=co[i]['qp'],t0=sec('Current'))
  for name in names[1:]:row[name]=100*sec(name)/row['t0']
  row['vs27']=100*sec('Raw28')/sec('Joint27')
  points.append(row)
 if save:save28('raw_points',points)
 else:assert tab28('raw_points')==[{k:str(v)for k,v in r.items()}for r in points]
 for c in ('LB','RA','all'):
  print(c,*[round(mean(p[k]for p in points if c=='all'or p['cfg']==c),4)for k in ['567','Joint27','Raw28','vs27']])
if __name__=='__main__':main()
