from export6 import *
import tempfile
def make(preview):
 dest=(report/'trial.zip')if preview else(pub/'N1-V6-kit.zip')
 files={}
 def put0(f,k=None):
  assert f.exists()
  key=k or f.name;assert key not in files,key
  files[key]=f
 put0(basezip(),'38P.zip');put0(proj/'Makefile')
 put0(lab/'check6.py','check.py');put0(report/'kit.md','README.md')
 for key in ('results','method'):
  f=report/(key+'.md')
  s=f.read_text().replace('../results/atg_e10_mixed/n1v6/','tables/').replace('tables/README.md','README.md').replace('tables/catalog.csv','metadata/catalog.csv')
  s=re.sub(r'\[([^\]]+)\]\(n1v5_\w+.md\)',r'\1',s)
  files['n1v6_'+key+'.md']=s.encode()
 if not preview:
  for ext in ('pdf','xlsx','html'):put0(pub/('N1-V6.'+ext))
 for k in ['encoder_lowdelay_nx2High.cfg','encoder_randomaccess_nx2High.cfg',*['per-sequence/'+s+'.cfg'for s in ('BQMall','Johnny','BasketballDrill','FourPeople','RaceHorsesC','BlowingBubbles')]]:put0(proj/'cfg'/k,'cfg/'+k)
 for pat in ('models/b*.json','tables/*.csv','ledger/*.py','lab/*.inc','lab/*.h','lab/*.cpp','metadata/*.json','metadata/catalog.csv'):
  for f in sorted(root.glob(pat)):
   if f.name in ('bvi.json','inputs.json','docs.json') or f.name.startswith(('early_','check_','phase_','splits','leaders_','strict1_','strict2_','subsets_')):continue
   put0(f,f.relative_to(root).as_posix())
 for v in ('bvi','inputs'):
  d0=rd(meta/(v+'.json'))
  for k,u in d0.items():
   u['file']='archive/'+k+'/stream.bin';u['log']='archive/'+k+'/enc.log'
  files['metadata/'+v+'.json']=json.dumps(d0,ensure_ascii=False).encode()
 for j in [0,1]:put0(v5/f'metadata/teacher{j}.json',f'metadata/teacher{j}.json')
 with zipfile.ZipFile(basezip())as z:
  for k in diff(31):files['seed/'+k]=z.read(k)
 for n in 'batch_identity bd6 build6 core cpu6 env6 eval6 export6 extras6 grid6 info6 layout6 learn6 limit6 metrics6 native6 observe6 pack packages6 query review6 scope6 source6 streams strict6 testmap time6 verify6'.split():put0(lab/(n+'.py'),'lab/'+n+'.py')
 files['lab/batch_test.py']=(lab/'batch_test.py').read_text().replace('Path("/home/zhy/videos")','Path.home()/"videos"').encode()
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  sums=[]
  for k,t in sorted(files.items()):
   b=t if isinstance(t,bytes)else t.read_bytes()
   if not k.endswith(('.zip','.xlsx','.pdf')):assert b'/home/zhy/'not in b and b'/mnt/e/'not in b,k
   z.writestr(k,b,compress_type=zipfile.ZIP_STORED if k.endswith(('.zip','.xlsx','.pdf'))else zipfile.ZIP_DEFLATED)
   sums.append(hashlib.sha256(b).hexdigest()+'  '+k)
  z.writestr('SHA256SUMS','\n'.join(sums)+'\n')
 with tempfile.TemporaryDirectory(dir=root)as tmp:
  with zipfile.ZipFile(dest)as z:
   z.extractall(tmp)
   for fn in ('README.md','n1v6_results.md','n1v6_method.md'):
    for path in re.findall(r'\]\(([^)]+)\)',z.read(fn).decode()):
     if preview and not(Path(tmp)/path).exists():continue
     assert path in z.namelist(),path
  subprocess.run([sys.executable,'-B','check.py'],cwd=tmp,check=True)
 log('verified',len(files),dest.name,dest.stat().st_size,sha(dest))
if __name__=='__main__':make('preview'in sys.argv)
