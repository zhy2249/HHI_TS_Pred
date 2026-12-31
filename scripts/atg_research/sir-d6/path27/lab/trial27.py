from frame27 import *
def data():
 origins=old()[1]
 rows=[dict(model=0,method='original',K=16,bytes=10112,desc='complete')];banks=[origins]
 for tag in ('joint','together'):
  values=np.load(work27/(tag+'.npz'))
  for i,z in enumerate(tab27(tag)):
   bank,group,id,u=[values[f'{i}_{j}'].astype(int) for j in range(4)]
   v=bank[group[:,None],id]
   if tag=='joint':v[:,:,0]=origins[:,:,0]
   assert np.array_equal(u,v)
   rows.append(dict(model=len(rows),method=tag,K=z['banks'],bytes=z['bytes'],desc='complete'));banks.append(v)
   if tag=='together'and int(z['banks'])in (8,16,32,64):
    for what in ('read','write'):
     h=u.copy()
     if what=='read':h[:,:,1:]=origins[:,:,1:]
     else:h[:,:,0]=origins[:,:,0]
     rows.append(dict(model=len(rows),method=tag,K=z['banks'],bytes=0,desc=what));banks.append(h)
 output('trial',rows,banks)
def output(key,rows,banks):
 save27(key+'_plan',rows)
 X=np.stack(banks).astype('<i2')
 assert X.shape==(len(rows),384,16,5)
 assert (abs(X[:,:,:,0])<=7).all()and (abs(X[:,:,:,1::2])<=127).all()and 0<=X[:,:,:,2::2].min()and X[:,:,:,2::2].max()<=255
 with (work27/(key+'.i16')).open('wb')as f:f.write(X.tobytes());f.flush();os.fsync(f.fileno())
def generate():
 s=(lab24/'bank24.hpp').read_text().replace('namespace bank24','namespace dense27')
 a=s.index('  auto x=Instance');b=s.index('  auto a=_mm256_slli_epi16',a)
 s=s[:a]+'''  auto base=_mm_loadu_si128((const __m128i*)current->r[ix].b[y]);
  auto coeff=_mm_loadu_si128((const __m128i*)current->r[ix].a[y]);
'''+s[b:]
 s=s.replace('using namespace bank23;', '''using namespace bank23;
struct Row{
 int8_t b[2][16];uint8_t a[2][16];
};
struct All{Row r[384];};
static thread_local const All*current=nullptr;''')
 put(lab27/'dense27.hpp',s)
 v=(lab24/'joined24.hpp').read_text().replace('common24','common27').replace('bank24','dense27').replace('joined24','test27')
 put(lab27/'test27.hpp',v)
def review(tag='trial',save=True):
 src=tab27(tag);b={r['i']:r for r in tab27('select_mark')};P=tab27(tag+'_plan')
 seen={r['i']:r for r in tab25('sample_select')};truth={r['i']:r for r in tab25('loop')if r['model']=='-1'}
 rows=[]
 for i,g in by(src,lambda r:r['i']).items():
  a=co[i];base=g[0]
  assert a['part']=='select' and b[i]['digest']==base['digest']==seen[i]['digest']
  assert base['payload']==truth[i]['payload'] and len(g)==len(P)
  for q,z in zip(g,P,strict=True):
   f=lambda k:100*(float(q[k])-float(base[k]))/int(a['bits'])
   assert q['model']==z['model']
   rows.append(dict(**z,i=i,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],payload=f('payload'),nominal=f('cost'),first=f('first'),later=f('cost')-f('first'),**{f'g{j}':f(f'g{j}')for j in range(7)}))
 out=report(rows,'payload nominal first later g0 g1 g2 g3 g4 g5 g6'.split(),list(P[0]))
 for k,q in [(tag+'_points',rows),(tag+'_summary',out)]:
  if save:save27(k,q)
  else:assert tab27(k)==[{a:str(b)for a,b in z.items()}for z in q]
 for k,v in by(out,lambda u:u['model']).items():
  if save:print(k,*[v[0][s]for s in ('method','K','desc')],*[round(a['payload'],5)for a in v],flush=True)
 return out
if __name__=='__main__':
 if len(sys.argv)==1:data();generate()
 else:review(sys.argv[1])
