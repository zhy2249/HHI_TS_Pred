from play import *
dest=p/'nj1-subsets.html'
def familydata():
 screens={'labels':{'main':'BQMall、Johnny','hold':'LB BasketballDrill、FourPeople · RA RaceHorsesC、BlowingBubbles','extra':'LB BasketballDrill、Johnny · RA BasketballDrill、PartyScene'}}
 y=idx(get('summary'),'name','window','cfg');tm=idx(get('timing'),'block','trial','ref','cfg')
 key=lambda h:round(float(h),7)if h not in (None,'')else None
 for f in ('R','H','B','L','Pr','B56','H56','L27','L28','L40','H78','SF'):
  cur=[dict(id='Current',mode=0,tables=0,shared=0,bytes=0,run='',**{k:[[0,0,100 if k=='main'else None,0]for _ in cfgs]for k in sets})]
  for mask0 in range(1,16):
   h='ALL' if mask0==15 else 'minus'+str((mask0^15).bit_length())if mask0.bit_count()==3 else ''.join(str(i+1)for i in range(4)if mask0>>i&1)
   n=aliases[f+'-'+h];q=tab[n,]
   banks=idx(get('banks'),'index');counts=cc.Counter(z for j in q['units'].split()for z in banks[j,]['keys'].split())
   assert len(counts)==int(q['tables'])
   b=next((stage for stage in ('main','joint','single') if (stage,n,'Current','LB')in tm),'')
   d0=dict(id=n,mode=int(q['id']),tables=int(q['tables']),shared=sum(u>1 for u in counts.values()),bytes=int(q['weight_B']),run={'main':'六轮同核','joint':'两轮同核','single':'两轮同核','':''}[b])
   for stage in sets:
    d0[stage]=[]
    for c in cfgs:
     z=y.get((n,stage,c),{})
     t=tm.get((b,n,'Current',c),{}).get('pct')if stage=='main'else None
     d0[stage].append([key(z.get('bd')),key(z.get('increment')),key(t),key(z.get('avg_per_regular'))])
   cur.append(d0)
  screens[f]=cur
 return screens
if __name__=='__main__':
 data=familydata()
 q=(lab/'selector.fragment').read_text()
 output=replace(q,'__N1_DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
 put(dest,output)
 body=dest.read_text()
 assert len(body.encode())<1000000 and '\\"'not in body and '\\n'not in body
 print(dest.name,len(body),len(data))
