from charge21 import *
def dev(i):
 z=co[i];assert z['part']=='select'
 inp=source[z['source']];src=Path(inp['file']);assert sha(src)==z['source']
 h=wk/'dev'/i.zfill(3);h.mkdir(parents=True,exist_ok=True)
 stem=h/'verify';target=stem.with_suffix('.pack')
 with (h/'test.log').open('w')as f:subprocess.run([wk/'replay21',i,root,stem,root/'path5/work/nodes'/i.zfill(3)/'node.data',root/'path4/work/signs'/i.zfill(3)/'phase.bin',work16/'keys'/i.zfill(3),'work/select.txt'],cwd=root,stdout=f,stderr=f,check=True)
 data=src.read_bytes()
 prev={}
 for a in tab21('cards'):
  prev[a['name']]=next(x for x in tab21('mix')if x['i']==i and x['idx']==a['idx'] and x['model']==a['mask'])
 rows=[]
 for v,(key,body)in zip(read(stem.with_suffix('.csv')),payload(data,target,list(codes),int(z['frames'])),strict=True):
  assert int(v['id'])==key
  name=codes[key]
  if key==65535:assert body==data
  if name=='Wave18':assert signal(body,key)==(work18/'dev'/i.zfill(3)/'Wave18.bin').read_bytes()
  if name in prev:
   k=prev[name]
   assert v['digest']==k['hash']and v['payload']==k['payload']and abs(float(v['nominal'])-float(k['cost']))<.001
   file=h/(name+'.bin');lg=h/(name+'.log');file.write_bytes(signal(body,key))
   with lg.open('w')as f:subprocess.run([wk/('Read21'+name),'-b',file,'--SEIDecodedPictureHash=1'],cwd=root,stdout=f,stderr=f,check=True)
   txt=lg.read_text();assert 'mode='+name in txt and f'identity=0x{key:04X}'in txt
   md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt)
   assert md==inp['md5']and len(md)==int(z['frames'])
   rows.append(dict(i=i,label=name,cfg=z['cfg'],seq=z['seq'],qp=z['qp'],frames=z['frames'],bits=count(file.read_bytes()),digest=v['digest'],stream=sha(file),log=sha(lg)))
 print(i,'identical',flush=True)
 target.unlink()
 return rows
if __name__=='__main__':
 z=sum((dev(i)for i in sys.argv[1:]),[]);save21('precheck',z)
