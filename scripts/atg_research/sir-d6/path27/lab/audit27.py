from bvi27 import *
def point(i):
 a=co[i];n=i.zfill(3)
 assert a['part']=='select'
 d=work27/'dev'/n
 if not (d/'done.json').is_file():
  d=work27/'audit'/n;d.mkdir(exist_ok=True,parents=True)
  stem=d/'verify'
  with (d/'log').open('w')as f:
   subprocess.run([work27/'replay27',i,root,stem,work5node(n),root/'path4/work/signs'/n/'phase.bin',work16/'keys'/n,'work/select.txt'],cwd=root,check=True,stdout=f,stderr=f)
  stem.with_suffix('.pack').unlink()
 u=read(d/'verify.csv');assert len(u)==7
 g={z['label']:z for z in tab27('packed')if z['i']==i}
 for z in u[3:]:
  r=g[codes[int(z['id'])]]
  assert r['payload']==z['payload']and r['digest']==z['digest'],(i,r,z)
 return [dict(i=i,seq=a['seq'],cfg=a['cfg'],label=codes[int(z['id'])],**z)for z in u[3:]]
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as f:
  rows=sum(f.map(point,[i for i in co if co[i]['part']=='select']),[])
 assert len(rows)==100
 save27('audit',rows)
 print(len(rows),sum(int(u['n'])for u in rows))
