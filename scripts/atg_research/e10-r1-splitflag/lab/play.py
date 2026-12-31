from capture import *
from models import *
plans=get('plan');members=idx(plans,'short');source0=idx(get('capture'),'case')
def bit(k,short):
 if short=='Current':return files(k)[0]
 return root/'streams'/short/(k+'.bin')
def play(k,core,zs,label,plan,keep):
 src,e0,md,win=files(k);tr=source0[k,]
 u=root/'work'/k;fd=u/label;mark=fd/'ok.json';app=root/'bin/replay'
 snap=dict(program=sha(app),plan=sha(plan),events=sha(e0),banks=sha(path0(k)),splits=sha(u/'sf.dat'),anchor=sha(src))
 assert snap['anchor']==tr['source']and snap['events']==tr['trace'] and snap['banks']==tr['banks'] and snap['splits']==tr['addr']
 if mark.exists():
  z0=rd(mark);assert all(v==z0[x]for x,v in snap.items())and sha(fd/'data.csv')==z0['results']
  if all(bit(k,x['short']).is_file()for x in zs if keep(x)):return rows(fd/'data.csv')
 path=fd/'pack.dat'
 rr=run([app,e0,path0(k),u/'sf.dat',plan,path,fd/'account.csv'],fd,'replay',core)
 assert (fd/'replay.log').read_text().split()==[str(len(md)),str(len(zs)+1)]
 acc=idx(rows(fd/'account.csv'),'id')
 anchor0=src.read_bytes();base=count(anchor0);n=len(md);cases={int(x['id']):x for x in zs}
 q=catalog0[k,'N1.1-C'];fps=(windows[k]['fps']if win=='main'else q['fps'])
 assert base==int(q['ref_bits'])
 out=[]
 for j,pay in payload(anchor0,path,[65535]+list(cases),n):
  if j==65535:assert pay==anchor0;continue
  r=cases[j];v0=signal(pay,int(r['sps'],16));tot=count(v0);cost=tot-count(pay)
  assert cost==int(q['header']);digest=hashlib.sha256(v0).hexdigest()
  if r['origin']:
   ref0=old7[k,]if r['origin']=='X7'else catalog0[k,r['origin']]
   assert ref0['digest']==digest and int(ref0['bits'])==tot,(k,r['short'],ref0['bits'],tot)
  if keep(r):
   f=bit(k,r['short']);f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(v0)
  a=acc[str(j),];assert int(a['events'])==int(tr['split']) and int(a['peak'])<=int(r['n'])
  out.append(dict(window=win,case=k,cfg=q['cfg'],seq=q['seq'],qp=q['qp'],start=q['start'],frames=n,fps=fps,short=r['short'],mode=j,scope=r['scope_name'],bits=tot,ref_bits=base,header=cost,rate=tot*int(fps)/1000/n,ref_rate=base*int(fps)/1000/n,y=q['y'],u=q['u'],v=q['v'],digest=digest,source=q['source'],events=a['events'],reads=a['reads'],peak=a['peak'],changed=a['changed_vs_C'],regular=tr['regular']))
 assert len(out)==len(zs)
 write(fd/'data.csv',out);put(mark,dict(**snap,results=sha(fd/'data.csv'),status=rr['status'],kib=rr['kib'],cases=len(out)))
 path.unlink();log(label,k,len(out),rr['kib']);return out
old7=idx(rows(X/'tables/x7_points.csv'),'case')
def runall():
 def lane(i):return sum((play(k,i*2,plans,'audit',meta/'final.list',lambda r: int(r['id'])<=32 or r['short'].endswith(('-T1','-T4')))for k in list(windows)[i::3]),[])
 with cf.ThreadPoolExecutor(3)as pool:out=sum(pool.map(lane,range(3)),[])
 write(tables/'points.csv',out)
if __name__=='__main__':runall()
