from check34 import *
from ctc30 import points,original,origin,file0,selected,where,match,verifylog,decoders
from lock34 import lock
from build33 import app as slimexe
from pilot33 import order
from out34 import account34
originals=['Current','567','Slim30']
sequence=originals+list(names)
bins={k:decoders[k]for k in ('Current','567')}
bins['Slim30']=slimexe('Slim30','Small')
bins.update({k:exe(k)for k in names})
apps={k:sha(v)for k,v in bins.items()}
signals={codes[k]:f'0x{k:04X}' for k in codes if codes[k]in names}
refs={(r['cid'],r['label']):r for r in tab33('source')if r['label']in originals}
previous={(r['cid'],r['curve']):r for r in tab33('native')if r['curve']=='Slim30'}
def zone(x):return work34/'ctc'/x['cid'].zfill(3)
def stream(x,k):return file0(x,k)if k in originals else zone(x)/(k+'.bin')
def emit(save=False):
 text=(lab34/'write34.cpp').read_text().replace('assert(argc==4)','assert(argc==5)')
 text=text.replace('Machine m(".");m.tape.load(".",item,f,"path16/work/keys/"','Machine m(argv[4]);m.tape.load(argv[4],item,f,string(argv[4])+"/path16/work/ctckeys/"')
 assert 'Machine m(argv[4]);'in text
 f=lab34/'panel34.cpp'
 if save:put(f,text);build34('panel34',['-w'])
 assert f.read_text()==text
def manifest(save=False):
 verify=lock(True);emit(False)
 assert verify=='137dc5604b80ad3e9ea11fecd23006ace1ec58c6cb94bafe4819a580c6b2d18c'
 u=account34('check',False)
 assert len(points)==44 and sum(int(x['frames'])for x in points)==1424 and len(previous)==44 and len(refs)==132
 manifest=dict(plan=verify,writer=sha(work34/'panel34'),src=sha(lab34/'panel34.cpp'),parent=sha(tb33/'source.csv'),panel=sha(tb30/'panel.csv'),apps=apps,order=sequence,reads='44 historical CTC points after freeze. 6 predetermined timing points, 1 warm-up and 6 cycles, paired medians, no CTC selection.')
 f=pub34/'matrix34.json'
 if save and not f.exists():put(f,json.dumps(manifest,indent=2)+'\n')
 assert json.loads(f.read_text())==manifest
 return sha(f)
def checklog(lg,truth,label):
 if label in originals:return verifylog(lg,truth,label)
 text=lg.read_text(errors='replace');v=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)
 assert v==truth and 'SIR-D6-34-R1 mode='+label in text and 'EP=batch'in text and 'identity='+signals[label]in text,(label,lg,len(v),len(truth))
 return dict(log=sha(lg),checked=len(v),secs=float(re.findall(r'Total Time:\s*([\d.]+) sec',text)[-1]))
def validate(x):
 cid=x['cid'];src,md=original(x);assert len(md)==int(x['frames'])
 assert hashlib.sha256('\n'.join(md).encode()).hexdigest()==match[cid]['order_sha']
 for label in originals:
  p0=stream(x,label);r=refs[cid,label]
  assert sha(p0)==r['stream'] and count(p0.read_bytes())==int(r['bits'])and r['frames']==r['checked']
  if label=='Slim30':
   r=previous[cid,label];assert r['stream']==sha(p0) and r['app']==apps[label]
  else:assert r['decoder']==apps[label]
 return src,md
def cases(x,sig,only):
 cid=x['cid'];src,md=validate(x);rec=match[cid]
 t=zone(x);t.mkdir(exist_ok=True,parents=True)
 marker=t/'ok.json';stem=t/'exact';f=stem.with_suffix('.pack')
 if marker.exists():
  q=json.loads(marker.read_text());assert q['matrix']==sig and q['csv']==sha(stem.with_suffix('.csv'))
  for r in q['rows']:
   label=r['label'];assert r['stream']==sha(stream(x,label)) and int(r['bits'])==count(stream(x,label).read_bytes())
   if label in names:
    g=checklog(t/(label+'.log'),md,label)
    assert r['log']==g['log']and r['checked']==g['checked'] and r['decoder']==apps[label]
  return q['rows']
 assert not only
 n=cid.zfill(3);item=next(z for z in tab16('keys_ctc')if z['i']==cid)
 assert rec['capture']==sha(origin(x)/'fields.bin')and rec['capture_log']==sha(origin(x)/'collect.log')
 assert item['src']==x['source'] and sha(work16/'ctckeys'/n/'missing')==item['new'] and x['extra']==item['old']
 assert sha(d5/'work'/(x['case']+'.rich'))==x['rich']
 with (t/'writer.log').open('w') as fp:subprocess.run([work34/'panel34','check',cid,stem,root],cwd=where,stdout=fp,stderr=fp,check=True)
 data=src.read_bytes();out=[]
 for row,(key,body)in zip(read(stem.with_suffix('.csv')),payload(data,f,list(codes),len(md)),strict=True):
  k=codes[key];encoded=body if key==65535 else signal(body,0xb13e if key==567 else key)
  assert int(row['id'])==key and row['frames']==x['frames'] and row['converted']=='0'and int(row['n'])==int(x['regular'])+int(x['ep'])
  p0=stream(x,k)
  if k in originals:
   r=refs[cid,k].copy();assert encoded==p0.read_bytes()and row['digest']==r['order']and row['payload']==r['payload']
   if k=='Slim30':r.update(log=previous[cid,k]['log'],decoder=apps[k])
   out.append(r);continue
  with p0.open('wb')as file:file.write(encoded);file.flush();os.fsync(file.fileno())
  lg=t/(k+'.log');run_log([bins[k],'-b',p0,'--SEIDecodedPictureHash=1'],root,lg)
  v=checklog(lg,md,k)
  b=count(encoded)
  z={j:x[j] for j in ['cid','case','window','cfg','seq','start','frames','qp','fps','ref_bits','ref_rate','y','u','v','source']}
  out.append(dict(**z,label=k,identity=signals[k],stream=sha(p0),bits=b,rate=b*int(x['fps'])/int(x['frames'])/1000,events=row['n'],nominal=row['nominal'],payload=row['payload'],file_bits=len(encoded)*8,header=(len(encoded)-len(body))*8,order=row['digest'],checked=len(md),decoder=apps[k],log=v['log']))
 assert [r['label']for r in out]==sequence
 put(marker,json.dumps(dict(matrix=sig,rows=out,csv=sha(stem.with_suffix('.csv')))));f.unlink()
 print('OK',x['case'],flush=True)
 return out
def testpanel(only=False):
 sig=manifest(not only)
 def lane(i):return sum([cases(x,sig,only)for x in points[i::2]],[])
 with cf.ThreadPoolExecutor(2)as pool:
  out=sum(pool.map(lane,[0,1]),[])
 assert len(out)==264
 if not only:save34('ctc',out)
 assert tab34('ctc')==[{k:str(v) for k,v in r.items()}for r in out]
 print('verified',len(out),sum(int(u['checked'])for u in out if u['label']in names),flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:emit(True)
 testpanel('verify'in sys.argv)
