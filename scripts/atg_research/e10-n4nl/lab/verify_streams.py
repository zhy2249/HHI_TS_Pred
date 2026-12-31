from verify_native import *
import functools,random
caseset={k:base(k)for k in cat}
uids={q['name']:q for t in banks for q in rows(tables/f'N{t}_modes.csv')}
info=uniq([q for t in banks for q in rows(tables/f'N{t}_points.csv')]+rows(tables/'base.csv'),'method','case')
programs={'Current':control,'NL4':target(),'R0':E/'bin/R0_3/DecoderApp'}
anchors={k:sha(f) for k,f in programs.items()}
assert anchors['Current']=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
def call(method,k,d,stem,n,core,pilot=False):
 z=info[method,k];sp=cat[k];t=int(z['task']);tp='Current' if method=='Current'else 'R0' if method.startswith('R0')else'NL4'
 inp=caseset[k]if tp=='Current'else baseline(t,k)if tp=='R0'else root/'streams'/method/(k+'.bin')
 assert sha(inp)==z['digest'];f=d/(stem+'.ok');out=d/(stem+'.log')
 tags=dict(case=k,method=method,cfg=sp['config'],sequence=sp['sequence'],qp=sp['qp'],n=n,core=core,program=anchors[tp],digest=z['digest'])
 if f.exists():
  old=rd(f)
  assert all(old[key]==val for key,val in tags.items())and old['log']==sha(out)
  return old
 if pilot:
  d.mkdir(parents=True,exist_ok=True);q=d/(stem+'.bin');q.write_bytes(prefix(inp.read_bytes(),n));inp=q
 args=[programs[tp],'-b',inp,'--SEIDecodedPictureHash=1']
 met=run(args,d,stem,core)
 text=out.read_text(errors='replace')
 if tp=='NL4':assert f"NL4 model=NL4 sampling=unified mode={z['mode']} identity=0x{int(z['code'],16):04X}"in text, text[:800]
 if tp=='R0':assert 'ER1 control model=Frozen-R0'in text and f"identity=0x{int(z['code'],16):04X}" in text
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)==cases[k]['md5'][:n],(method,k)
 result=dict(**tags,**met,log=sha(out))
 put(f,result)
 if pilot:inp.unlink()
 return result
def pilot():
 tests=['LB_BQMall_s64_f32_q27','RA_Johnny_s64_n33_q27']
 work=[]
 for k in tests:
  for m in uids:work.append((m,k))
 random.Random(87319).shuffle(work)
 def lane(i):
  result=[]
  for m,k in work[i::4]:
   result.append(call(m,k,root/'audit'/k,m,3,2*i,True))
   if len(result)%40==0:log('short',i,len(result))
  return result
 with cf.ThreadPoolExecutor(4)as pool:r=sum(pool.map(lane,range(4)),[])
 write(tables/'prefix.csv',r);os.sync()
 log('prefix',len(r),sum(q['cpu'] for q in r),max(q['kib']for q in r))
def plan():
 p0=p/'e10-st1/tables/decoded.csv'
 estimated={x['case']:float(x['cpu']) for x in rows(p0) if x['method']=='Current'}
 loads={i*2:0. for i in range(6)};alloc={}
 for k in sorted(cat,key=lambda x:-estimated[x]):
  i=min(loads,key=loads.get);loads[i]+=estimated[k];alloc[k]=i
 plan0=[]
 main=['N'+str(t)+'_63' for t in banks]
 old=['R0_G3_N'+str(t)for t in banks]
 small=[m for m,z in uids.items()if z['kind']=='单' and z['scope']=='语法']
 for k,s in cat.items():
  full=main+old
  cards=[('Current','warm'),('N4_63','warm')]
  for i in (0,1):
   seq=full+(small if i==0 else [])
   random.Random(2738+list(cat).index(k)*8+i).shuffle(seq)
   sets=['Current']
   for j in range(0,len(seq),10):sets+=seq[j:j+10]+['Current']
   cards+=[(a,str(i*2+1))for a in sets]+[(a,str(i*2+2))for a in sets[::-1]]
  for idx,(a,r)in enumerate(cards):plan0.append(dict(case=k,num=idx,core=alloc[k],method=a,round=r))
 write(tables/'timer_plan.csv',plan0)
 return plan0
def timed():
 cards=plan()
 log('timing',len(cards))
 def lane(i):
  ans=[]
  for x in cards:
   if x['core']!=i:continue
   k=x['case'];a=x['method'];name=str(x['num'])+'_'+a
   q=call(a,k,root/'clock'/k,name,int(cat[k]['frames']),i)
   ans.append(dict(**q,num=x['num'],round=x['round']))
   if len(ans)%45==0:log('clock',i,len(ans),q['kib']);os.sync()
  return ans
 with cf.ThreadPoolExecutor(6)as pool:r=sum(pool.map(lane,range(0,12,2)),[])
 write(tables/'timer.csv',r);log('timer',len(r),max(q['kib']for q in r));os.sync()
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 if sys.argv[1]=='clock':timed()

