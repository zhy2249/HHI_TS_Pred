from design import *
az=db(rows(A/'tables/points.csv'),'run','case')
ma=db(docs('ma1/points'),'run','case')
er=db(docs('er1/points'),'method','case')
ed=db(rows(E/'tables/verified.csv'),'method','case')
st=db(docs('streams'),'method','case')
cross=db(docs('ma1_cross/points'),'model','arm','case')
ms6=db(docs('ma1_cross/groups'),'model','arm')
audit={g:sha(E/'bin'/f'R0_{g}'/'DecoderApp') for g in (1,2,3)}
def digest(s):return hashlib.sha256(s).hexdigest()
def prior(g,n,k):return er[moth(g)+{'ALL':'all','SIX':'six'}.get(n,n),k]
def one(g,k):
 case=cat[k];src=ref(k);d0=root/'work'/str(g)/k;stat0=rd(d0/'computed.json');plan=profiles(g)
 prog=root/'bin/verify';assert stat0['exe']==sha(prog)and stat0['payload']==sha(d0/'payload.dat')
 nframe=int(case['frames']);bs=count(src)
 prod=st['prod'+str(g),k];control=st['ref',k]
 assert digest(src)==control['stream'] and prod['rec']==control['rec'] and int(prod['md5'])==nframe
 hdr=int(prior(g,'ALL',k)['header_bits'])
 cur=dict((n,x)for (ident,n,_,_),(code,x)in zip(plan,payload(src,d0/'payload.dat',[t[0]for t in plan],nframe),strict=True)if ident==code)
 assert len(cur)==len(plan)and cur['Current']==src
 assert cur['JOIN20']==cur['ALL']==cur['JOIN7']
 assert cur['SIX']==cur['JOIN9']==cur['noQ']
 fwork=rows(d0/'work.csv')
 assert len(fwork)==20 and sum(int(s['tables'])for s in fwork)==[0,151,286,354][g]
 for q in protocol[g]:
  u=q['run'];point=az[u,k];raw=cur[u];sig=int(q['identity'],16)
  assert int(point['sps'],16)==sig
  a=signal(raw,sig)
  assert digest(a)==point['stream'] and point['reference']==case['source'] and int(point['bits'])==count(a)==int(ma[u,k]['bits'])
  assert int(point['scope'],16)==int(q['active'],16)
  assert all(float(ma[u,k]['test_psnr_'+s+'_db'])==float(case[s])for s in 'yuv')
 assert cur[f'G{g}_A8']==cur['ALL']
 for n,op in [('N1','A1'),('N2','A2'),('N3','O09'),('N4','O10'),('N5','O13'),('noN2','D02'),('noN3','D09'),('noN4','D10'),('noN5','D13')]:
  assert cur[n]==cur[f'G{g}_'+op]
 for n,op in [('Q','Q'),('SIX','NM'),('N6','Merge')]:
  z=cross[str(g),op,k];sig=int(ms6[str(g),op]['logical_header'],16)
  assert digest(signal(cur[n],sig))==z['digest'] and int(z['bits'])==count(cur[n])+hdr
 for n in ('ALL','SIX',*list(mask)[:6]):
  r=prior(g,n,k);q=ed[r['method'],k]
  b=signal(cur[n],int(r['code'],16))
  assert b==(evroot/r['method']/(k+'.bin')).read_bytes(),(r['method'],k)
  assert digest(b)==q['stream']==r['digest'] and int(r['bits'])==count(b) and q['app']==audit[g]
  assert int(q['verified'])==nframe and q['status']=='0' and int(r['ref_bits'])==bs
  assert count(b)-count(cur[n])==hdr
  if n=='ALL':
   assert digest(b)==prod['stream'] and len(b)==int(prod['bytes'])
   assert all(signal(cur[u],int(r['code'],16))==b for u in ('JOIN7','JOIN20'))
  if n in ['ALL','SIX']:
   z=signal(cur['JOIN7' if n=='ALL' else 'JOIN9'],int(r['code'],16))
   assert z==b
   (d0/('joined_'+n+'.bin')).write_bytes(z)
 inf=[]
 for n in ('Current','ALL','JOIN7','JOIN20','JOIN9','SIX',*mask,*('no'+t for t in mask),*('less'+t for t in mask if t!='Q')):
  raw=count(cur[n]);bits=raw+(0 if n=='Current'else hdr)
  if n=='ALL':bits=int(prod['bits'])
  if n.startswith('JOIN'):
   version=prior(g,'SIX' if n=='JOIN9'else'ALL',k)['code']
   bits=count(signal(cur[n],int(version,16)))
   assert bits==raw+hdr
  status='Current'if n=='Current'else '原编码身份'if n in ['ALL','JOIN7','JOIN20','JOIN9','SIX',*list(mask)[:6]]else '已有离线 Q'if n=='Q'else '同长度信令重放'
  inf.append(dict(group=g,model=gt(g),case=k,cfg=case['config'],seq=case['sequence'],start=case['start'],frames=nframe,qp=case['qp'],name=n,bits=bits,ref_bits=bs,without_header=raw,header=bits-raw,kbps=bits*int(case['fps'])/1000/nframe,current_kbps=bs*int(case['fps'])/1000/nframe,y=case['y'],u=case['u'],v=case['v'],status=status))
 r=dict(group=g,case=k,frames=nframe,regular=sum(int(s['events'])for s in fwork),hits=sum(int(s['hits'])for s in fwork),applied=sum(int(s['applied'])for s in fwork),changed=sum(int(s['changed'])for s in fwork),feedback=sum(int(s['feedback'])for s in fwork),slots=stat0['slots'],sha256=prod['stream'],join20=digest(signal(cur['JOIN20'],int(prod['marker'],16))),join7=digest(signal(cur['JOIN7'],int(prod['marker'],16))),six=prior(g,'SIX',k)['digest'],join9=sha(d0/'joined_SIX.bin'),original_recon=prod['rec'],current=control['stream'],MA1_matches=len(protocol[g]),R0_matches=8,trace_sha256=stat0['trace'],checked=stat0['exe'])
 assert r['sha256']==r['join20']==r['join7']and r['six']==r['join9']
 return r,inf,[dict(group=g,case=k,cfg=case['config'],**x)for x in fwork]
def check():
 out=[];cost=[];pts=[]
 def worker(g):return [one(g,k)for k in cat]
 with cf.ThreadPoolExecutor(2)as pool:
  for a in pool.map(worker,[1,2,3]):
   for x,y,z in a:out.append(x);pts+=y;cost+=z
 write(tables/'identity.csv',out);write(tables/'points.csv',pts);write(tables/'work.csv',cost)
 for g in [1,2,3]:
  a=[q for q in out if q['group']==g]
  print(g,len(a),sum(q['regular']for q in a),sum(q['feedback']for q in a),sum(q['MA1_matches']for q in a))
if __name__=='__main__':check()

