from charge16 import *
def dev(i):
 z=co[i];assert z['part']=='select'
 inp=source[z['source']];src=Path(inp['file']);assert sha(src)==z['source']
 h=wk/'dev'/i.zfill(3);h.mkdir(parents=True,exist_ok=True)
 stem=h/'verify';target=stem.with_suffix('.pack')
 with (h/'test.log').open('w')as f:subprocess.run([wk/'replay16',i,root,stem,root/'path5/work/nodes'/i.zfill(3)/'node.data',root/'path4/work/signs'/i.zfill(3)/'phase.bin',wk/'keys'/i.zfill(3),'work/select.txt'],cwd=root,stdout=f,stderr=f,check=True)
 data=src.read_bytes()
 prev={(u['model'],u['engine']):u for u in tab16('trial')if u['i']==i}
 rows=[]
 for v,(key,body)in zip(read(stem.with_suffix('.csv')),payload(data,target,list(codes),int(z['frames'])),strict=True):
  assert int(v['id'])==key
  name=codes[key]
  if key==65535:assert body==data
  if name.startswith('Sum'):
   k=prev[('Z4'if key==0xd670 else 'Z1')+'_71',name[3:]]
   assert v['digest']==k['digest']and v['payload']==k['payload']and abs(float(v['nominal'])-float(k['bits']))<.001
   file=h/(name+'.bin');lg=h/(name+'.log');file.write_bytes(signal(body,key))
   with lg.open('w')as f:subprocess.run([wk/('Read16'+name),'-b',file,'--SEIDecodedPictureHash=1'],cwd=root,stdout=f,stderr=f,check=True)
   txt=lg.read_text();assert 'mode='+name in txt and f'identity=0x{key:04X}'in txt
   md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt)
   assert md==inp['md5']and len(md)==int(z['frames'])
   rows.append(dict(i=i,label=name,cfg=z['cfg'],seq=z['seq'],qp=z['qp'],frames=z['frames'],bits=count(file.read_bytes()),digest=v['digest'],stream=sha(file),log=sha(lg)))
 print(i,'identical',flush=True)
 target.unlink()
 return rows
if __name__=='__main__':
 z=sum((dev(i)for i in sys.argv[1:]),[]);save16('precheck',z)
