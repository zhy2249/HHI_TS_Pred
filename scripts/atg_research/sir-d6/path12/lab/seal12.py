from twelve import *
models={'Axis8':(1,6,9,'Pulse8',0xd68c),'Axis4':(0,4,8,'Pulse4',0xd65c)}
def check(part):
 a=tab12('verified_'+part);old={(x['i'],x['label']):x for x in tab11('verified_'+part)}
 assert len(a)==len(old)==len({(x['i'],x['label'])for x in a})
 lag={(r['i'],r['k'],r['b']):r for r in tab12('lag_score')}
 obs={r['i']:r for r in read(root/'path4/tables'/('sources_'+part+'.csv'))}if part!='check'else {r['i']:r for r in tab12('sources_check')}
 for r in a:
  i,k=r['i'],r['label'];j,d,b,key,mark=models[k];q=old[i,key]
  assert all(q[t]==r[t]for t in ('n','frames','active','paths'))
  assert q['batches']==r['published']and q['digest']==r['inner']and q['cost']==r['base']
  assert int(r['raw'])==int(r['n'])-int(r['active'])==int(obs[i]['n'])
  assert obs[i]['src']==co[i]['source']and co[i]['part']==part
  if part=='select':
   v=lag[i,str(j),str(b)]
   assert v['digest']==r['signhash']and v['active']==r['converted']
   assert abs(float(v['gain'])*int(co[i]['bits'])/100-float(r['outside'])-float(r['inside']))<1e-5
 print(part,len(a)//2,sum(int(r['raw'])for r in a)//2)
def freeze():
 prev=pub11/'frozen.json'
 assert sha(prev)=='c8cebb15003810bc3aa3b95e26e578d466f1ef485c9e250e6663b81bc3dfbca7'
 for k,v in json.loads(prev.read_text())['files'].items():assert sha(root/k)==v,k
 assert len({r['seq']for r in co.values()})==29 and all(len({z['part']for z in rows})==1 for rows in by(list(co.values()),lambda v:v['seq']).values())
 for part in ('train','select'):check(part)
 for name,(j,d,b,old,code)in models.items():
  v=[r for r in tab12('lag_comp')if r['k']==str(j)and r['b']==str(b)]
  assert len(v)==2 and all(int(r['positive'])==4 for r in v)
 p=[prev,t/'cohort.csv',root/'SIR-D6-v3.md',work8/'Proj4.dat',w7/'Edge4.int',work10/'V8.dat',work10/'V2.dat',work11/'S00_8.dat',work11/'B10_8.dat',lab11/'pulse11.hpp',lab11/'shared11.hpp',lab11/'fused_core.hpp',root/'path4/lab/phase4.hpp',root/'path4/lab/catch4.py',work12/'link.w',work12/'lag12.dat']
 p.extend(lab12/k for k in 'link12.cpp link12.hpp link12.py pilot12.cpp pilot12.py compile12.py priors12.hpp lag12.hpp spatial12.hpp visible12.hpp positions12.hpp match12.cpp collect12.py make12.py insert12.py decoder12.cpp replay12.cpp charge12.py seal12.py'.split())
 p.extend(tb12/(k+'.csv')for k in 'lag_comp lag_score lag_clip direct_train direct_select verified_train verified_select link_score'.split())
 data=dict(identity='SIR-D6-12-R1',models=models,primary='Axis8',compact='Axis4',choice='Two unused direct-sign tasks of the Pulse score response. Six lag channels with 512 entries, or four with 256. Select on 4 development sources after 19 training sources. No separate LB and RA models. Keep direct EP where response is zero.',validation='35 BVI historical files independently replayed with original Current paths. If positive group means for each model relative to its matched parent in both configs, reuse the authorized 44 short windows, validate native decoders and time the same six points in a 5-way rotation with Current, 567, Pulse8, Axis4 and Axis8.',files={str(f.relative_to(root)):sha(f)for f in p})
 z=pub12/'frozen.json';s=json.dumps(data,indent=2)+'\n'
 if z.exists():assert z.read_text()==s
 else:put(z,s)
 print(sha(z))
if __name__=='__main__':freeze()if len(sys.argv)==1 else check(sys.argv[1])

