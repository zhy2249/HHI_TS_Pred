from tally import *
from streams import prefix,typ,nal
rel=proj/'bin/release'
dec=rel/'DecoderApp';enc=rel/'EncoderApp';anchor=A/'bin/Current/DecoderApp'
exe={'fd':dec,'anchor':anchor}
@__import__('functools').lru_cache(None)
def appid(app):return sha(app)
def file(u,k):return ref(k) if u=='Current'else root/'streams'/str(info[u]['mode'])/(k+'.bin')
def readback(u,k,num,folder,s,core,save=False):
 path=file(u,k);d0=p0[u,k];name=str(s);app=anchor if u=='Current'else dec
 v=dict(method=u,id=idstr(u),case=k,cfg=cat[k]['config'],seq=cat[k]['sequence'],qp=cat[k]['qp'],core=core,n=num,app=appid(app),stream=d0['digest'])
 assert sha(path)==v['stream']
 mark=folder/(name+'.ok');out=folder/(name+'.log')
 if mark.exists():
  r=rd(mark)
  if all(r[x]==y for x,y in v.items()) and r['log']==sha(out)and (not save or r['recon']):return r
 folder.mkdir(exist_ok=True,parents=True)
 part=num<int(cat[k]['frames'])
 if part:
  temp=folder/(name+'.bin');temp.write_bytes(prefix(path.read_bytes(),num));path=temp
 args=[app,'-b',path,'--SEIDecodedPictureHash=1'];yuv=folder/(name+'.yuv')
 if save:args+=['--OutputBitDepth=10','--UpscaledOutput=2','-o',yuv]
 r=run(args,folder,name,core)
 text=out.read_text(errors='replace')
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)==cases[k]['md5'][:num],(name,k,u,text[-510:])
 if u!='Current':
  assert ('mode='+str(info[u]['mode'])+' identity='+info[u]['sps'])in text,(u,text[:600])
 rec=''
 if save:
  rec=sha(yuv);assert not part and rec==rd(old/'verify/ref'/k/'complete.json')['rec'];yuv.unlink()
 if part:temp.unlink()
 data=dict(**v,log=sha(out),recon=rec,**r);put(mark,data)
 return data
def pilot():
 ks=['LB_BQMall_s64_f32_q27','RA_Johnny_s64_n33_q27']
 first=[groupkey(g,t)for g in cohorts for t in (0,7)]+['X3','X5','X6','S1']
 unit=list(dict.fromkeys(first+list(info)))
 def lane(i):
  a=[]
  for u in unit[i::5]:
   for k in ks:a.append(readback(u,k,3,root/'verify'/k,str(info[u]['mode']),2*i))
   if len(a)%30==0:log('prefix',i,len(a))
  return a
 with cf.ThreadPoolExecutor(5)as pool:a=sum(pool.map(lane,range(5)),[])
 write(tables/'prefix.csv',a);log('passed',len(a));os.sync()
if __name__=='__main__':pilot()

