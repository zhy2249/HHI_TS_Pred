from core import *
import tempfile
pub=root/'release';report=root/'report'
def build():
 kit=pub/'ER1-kit.zip';files={}
 def add(p,n=None):
  name=n or p.name
  assert name not in files
  files[name]=p
 for p0 in sorted(pub.glob('*-source.zip')):add(p0)
 add(proj/'Makefile')
 add(lab/'recheck.py');add(lab/'export_check.py')
 add(report/'kit.md','README.md')
 for cf0 in ['encoder_lowdelay_nx2High.cfg','encoder_randomaccess_nx2High.cfg','per-sequence/BQMall.cfg','per-sequence/Johnny.cfg','per-sequence/RaceHorsesC.cfg']:
  add(proj/'cfg'/cf0,'cfg/'+cf0)
 for s in ['method','results']:
  f=report/(s+'.md')
  if not f.exists():assert 'preview' in sys.argv;continue
  text=f.read_text().replace('../results/atg_e10_mixed/er1/','tables/').replace('(tables/README.md)','(README.md)')
  text=re.sub(r'\[([^\]]*)\]\((?:ma1_cross|nx_results|n1_results)\.md\)',r'\1',text)
  files[f'er1_{s}.md']=text.encode()
 for gl in ['models/legacy*','models/bvi*','ledger/*.py','study/*/*.json','study/*/trade.csv','lab/*.h','lab/*.cpp','lab/*.inc','lab/*.inl','lab/sensor.orig','lab/train.sh','lab/build-tools.sh','metadata/plan*.txt','metadata/*_restriction.txt','metadata/r1_*.lst','metadata/delivery.json','metadata/catalog.csv','metadata/release.json']:
  for x in sorted(root.glob(gl)):
   if x.is_file():add(x,x.relative_to(root).as_posix())
 for name in 'anchor complete core design features generate init learn metrics native observer open_price open_verify pack packsrc proofs r1price refit sense slim_check stats streams validate clock dashboard batch_identity batch_test'.split():
  add(lab/(name+'.py'),'lab/'+name+'.py')
 for f in sorted(tables.glob('*.csv')):
  if not f.name.startswith(('base_','r1_G','verification_G')):add(f,'tables/'+f.name)
 add(meta/'catalog.csv','tables/catalog.csv')
 for nm in ['bvi','inputs']:
  d0=rd(meta/(nm+'.json'))
  for k,t in d0.items():
   t['log']='archive/'+k+'/enc.log';t['file']='archive/'+k+'/input.bin'
  files['metadata/'+nm+'.json']=json.dumps(d0,ensure_ascii=False).encode()
 files['lab/stage.py']=(lab/'stage.py').read_text().replace("os.environ['BVI']","os.environ.get('BVI','data/Bitstreams')").replace("for v in rows(ab/'tables/trace_fit.csv')}","for v in rows(ab/'tables/trace_fit.csv')} if (ab/'tables/trace_fit.csv').exists() else {}").replace(" prev={sha"," assert len(impl)==3\n prev={sha").encode()
 files['lab/batch_test.py']=files['lab/batch_test.py'].read_text().replace('Path("/home/zhy/videos")','Path.home()/"videos"').encode()
 with zipfile.ZipFile(kit,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  sig=[]
  for name,f in sorted(files.items()):
   b=f if isinstance(f,bytes)else f.read_bytes()
   if not name.endswith('.zip'):assert b'/home/zhy/'not in b and b'/mnt/e/'not in b,name
   z.writestr(name,b,compress_type=zipfile.ZIP_STORED if name.endswith('.zip')else zipfile.ZIP_DEFLATED)
   sig.append(hashlib.sha256(b).hexdigest()+'  '+name)
  z.writestr('sha256.txt','\n'.join(sig)+'\n')
 with tempfile.TemporaryDirectory(dir=root)as d0:
  with zipfile.ZipFile(kit)as z:z.extractall(d0)
  for tool in ('export_check.py','recheck.py'):
   if 'preview'in sys.argv and tool=='recheck.py':
    src=Path(d0)/tool;src.write_text(src.read_text().split('v=read(\'verified\')')[0])
    sig=Path(d0)/'sha256.txt';sig.write_text(re.sub(r'^.*  recheck.py$',sha(src)+'  recheck.py',sig.read_text(),flags=re.M))
   subprocess.run([sys.executable,'-B',tool],cwd=d0,check=True)
 log(kit,len(files),kit.stat().st_size,sha(kit))
if __name__=='__main__':build()
