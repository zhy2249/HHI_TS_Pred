from shared import *
def verify():
 b=rd(meta/'bvi.json');src=table('bvi_sources');files=table('trace')
 assert len(src)==len(b)==137
 assert len(files)==153 and len(table('recon'))==76 and len(table('native'))==12
 assert all(r['md5']==r['frames']for r in files)
 assert all(v['source']==cases[k]['sha256'] for k,v in cat.items())
 assert sha(tables/'bvi_sources.csv')==sha(n1/'tables/bvi_sources.csv')
 expected=set()
 for v in src:
  key=v['case'];expected.add(v['raw'])
  assert v['stream']==b[key]['sha256'] and not any(x in key for x in seqs)
 assert len(expected)==29 and not expected.intersection(r['raw']for r in cat.values())
 assert len({q['src']for q in files})==153
 assert sha(cm/'NXForest.inl')==rd(meta/'freeze.json')['bank']
 assert sha(lab/'fit.cpp')==rd(meta/'freeze.json')['train']
 for model,s in rd(meta/'freeze.json')['models'].items():assert sha(root/'models'/model)==s
 for v in table('native'):
  assert v['status']==('replay_byte_exact'if int(v['task'])else'original_byte_exact')
 for g in order:
  assert len(table(f'points{g}'))==16*(len(masks(g))+1)
  for v in table(f'points{g}'):
   m=int(v['mask'])
   assert int(v['code'],16)==identity(g,m)
   assert v['reference']==cat[v['case']]['source']
   assert int(v['signal_bits'])==(0 if not m else 48 if v['cfg']=='RA'and v['seq']=='Johnny'else 24)
   pp=root/f'N{g}'/'replay'/v['case']
   assert rd(pp/'done.json')['tag']['binary']==sha(root/f'N{g}'/'replay_nx')
   if m:assert sha(pp/f'{m}.bin')==v['stream']
 def unpack(q):return tuple(int(y)for y in q.split())
 fit=[];meas=[]
 for g in order:
  lines=(root/f'log/fit{g}.err').read_text().splitlines()
  for s in lines:
   if not s or not s[0].isdigit():continue
   t,j,mask,k,n,used,trees,nodes=unpack(s);assert j==g
   fit.append(dict(group=g,mask=mask,kind=k,sampled=n,used=used,trees=trees,nodes=nodes))
  v0=rows(tables/f'work{g}.csv');identity0=by(table(f'points{g}'),'case','mask')
  for case in cat:
   z=[r for r in v0 if r['case']==case and r['mask']=='0'];assert len(z)==4
   ok=rd(root/f'N{g}'/'replay'/case/'done.json')
   assert ok['tag']['source']==cat[case]['source']
   assert identity0[case,'0']['stream']==cat[case]['source']
   meas.append(dict(group=g,case=case,frames=cat[case]['frames'],status='Current_byte_match+all_integer_inverse',**ok['tag']))
 write(tables/'fit_count.csv',sorted(fit,key=lambda t:(order.index(t['group']),t['mask'],t['kind'])))
 write(tables/'audit.csv',meas)
 assert len(fit)==376
def release():
 zf=pub/'NX-R1-source.zip'
 st=sorted(p for p in (proj/'source').rglob('*')if p.is_file())
 assert all(p.suffix not in {'.o','.a','.bin','.exe','.yuv','.pyc'}for p in st)
 with zipfile.ZipFile(zf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for f in st:z.write(f,f.relative_to(proj).as_posix())
 with zipfile.ZipFile(zf)as z:
  assert z.testzip()==None
  assert z.namelist()==[p.relative_to(proj).as_posix()for p in st]
  for f in st:assert hashlib.sha256(z.read(f.relative_to(proj).as_posix())).hexdigest()==sha(f)
 changed=sorted(subprocess.check_output(['git','status','--porcelain','-uall'],cwd=proj).decode().splitlines())
 entries=[]
 for x in changed:
  p0=x[3:];f=proj/p0
  assert p0.startswith('source/')or p0=='Makefile'
  oldhash=hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+p0],cwd=proj)).hexdigest()if x.startswith(' M')else''
  entries.append(dict(path=p0,original=oldhash,release=sha(f)))
 write(tables/'sources.csv',entries)
 programs=[]
 def track(r,f):programs.append(dict(role=r,name=f.name,sha256=sha(f),bytes=f.stat().st_size))
 for f in ['DecoderApp','EncoderApp']:
  track('Current',ab/'bin/Current'/f);track('macro0',root/'off'/f)
 for f in ['Observer','fit','EncoderApp','DecoderApp','DecoderAnalyserApp']:
  track('NX-R1',root/'bin'/f)
 for g in order:
  track('N'+str(g),root/f'N{g}'/'replay_nx');track('N'+str(g),root/f'bin/g{g}'/'EncoderApp')
 track('source',zf);track('model',cm/'NXForest.inl');track('BD',root/'ledger/ts_results_ledger.py')
 write(tables/'programs.csv',programs)
 print('zipped',len(st),len(entries),sha(zf))
def judge():
 ref=by(table('summary'),'group','cfg','mask','base')
 bycases=by(table('training'),'group','cfg','kind')
 out=[]
 for g in order:
  for mask in masks(g):
   selected=[q for q in table('fit_count')if int(q['group'])==g and refslot(g,mask,int(q['kind']))==int(q['mask'])]
   true=sum(int(q['used']) for q in selected)
   out.append(dict(group=g,mask=mask,method=name(g,mask),conditions=label(g,mask),active_records=true,model_B=amount(g,mask),identity=f'0x{identity(g,mask):04X}',physical=depends(g,mask)))
 write(tables/'models.csv',out)
 print('primary',[(r['group'],r['active_records'])for r in out if mx(r['group'])==r['mask']])
if __name__=='__main__':verify();release();judge()
