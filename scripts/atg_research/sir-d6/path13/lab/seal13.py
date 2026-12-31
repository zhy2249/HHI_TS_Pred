from thirteen import *
models={'PrismH':(13,2,'Axis8',0xd68d),'PrismS':(3,0,'Axis8',0xd65d)}
def check(part):
 q={v['i']:v for v in tab12('verified_'+part)if v['label']=='Axis8'}
 z={(r['i'],r['id']):r for r in tab13('bound')}
 x=by(tab13('verified_'+part),lambda v:v['i'])
 assert x.keys()==q.keys()
 for i,a in x.items():
  assert len(a)==3 and a[0]['digest']==q[i]['digest']and abs(float(a[0]['cost'])-float(q[i]['cost']))<1e-4
  for f in a[1:]:
   k=str(models[f['label']][0]);assert f['regular']==co[i]['regular']
   if part=='select':
    assert z[i,k]['hash']==f['reg']and abs(float(z[i,k]['score'])-float(f['gain']))<1e-7
 print(part,len(x),sum(int(b[0]['n'])for b in x.values()))
def freeze():
 prev=pub12/'frozen.json'
 assert sha(prev)=='977e9d4a51c8b01f66ff1cb202af722d6dde2d2c9835e9dd7908f5e0feeac842'
 for k,v in json.loads(prev.read_text())['files'].items():assert sha(root/k)==v,k
 assert len({r['seq']for r in co.values()})==29 and all(len({z['part']for z in rows})==1 for rows in by(list(co.values()),lambda v:v['seq']).values())
 check('select')
 for part,n in [('train',77),('select',25)]:
  l=tab13('snap_'+part);assert len(l)==n
  for v in l:
   j=co[v['i']];assert j['part']==part and j['source']==v['src']and j['regular']==v['regular']
 for name,(key,mode,old,code)in models.items():
  v=[r for r in tab13('bound_summary')if r['id']==str(key)]
  assert len(v)==2 and all(float(r['low'])>0 for r in v)
 p=[prev,t/'cohort.csv',root/'SIR-D6-v3.md',work8/'Proj4.dat',w7/'Edge4.int',work10/'V8.dat',work11/'S00_8.dat',lab11/'pulse11.hpp',lab11/'shared11.hpp',lab11/'fused_core.hpp',lab12/'spatial12.hpp',lab12/'positions12.hpp',lab12/'priors12.hpp',lab12/'lag12.hpp',lab12/'visible12.hpp',lab12/'insert12.py',work13/'atom3.dat',work13/'atom13.dat']
 p.extend(lab13/k for k in 'lloyd13.py sparse13.py group13.py pool13.py group13.cpp pool13.hpp pool13.cpp probe13.hpp observer13.hpp bound13.cpp bound13.py blend13.hpp prism13.hpp match13.cpp make13.py decoder13.cpp replay13.cpp charge13.py seal13.py'.split())
 p.extend(tb13/(k+'.csv')for k in 'snap_train snap_select cap_train cap_select columns lloyd bound bound_clips bound_summary verified_select'.split())
 data=dict(identity='SIR-D6-13-R1',models=models,primary='PrismH',compact='PrismS',choice='Fit 256 metric-sharing eight-dimensional readout vectors on 19 BVI sources. Primary includes a single common slow clock, comparator uses no new dynamic memory. Select on 4 development sources. Both share Axis8, no configuration switch. Both positive on each source in LB/RA.',validation='35 previously seen BVI check streams after freeze. If positive group means vs Axis8 on both configs for both candidates, reuse the authorized 44 short streams for both frozen candidates, native decode, and same six-point timing rotation with Current, 567 and Axis8. Once a candidate crosses -3.00% LB7 unrounded, shift to efficiency.',files={str(f.relative_to(root)):sha(f)for f in p})
 z=pub13/'frozen.json';s=json.dumps(data,indent=2)+'\n'
 if z.exists():assert z.read_text()==s
 else:put(z,s)
 print(sha(z))
if __name__=='__main__':freeze()if len(sys.argv)==1 else check(sys.argv[1])
