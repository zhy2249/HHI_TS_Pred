from registry import *
import tempfile
def kit(preview):
 f=pub/'N1-V5-kit.zip';files={}
 def reg(f,key=None):
  k=key or f.name;assert k not in files
  files[k]=f
 for t in read('release'):reg(pub/t['package'])
 if not preview:
  for ext in ('pdf','xlsx','html'):reg(pub/('N1-V5.'+ext))
 reg(proj/'Makefile')
 reg(lab/'check5.py','check.py')
 reg(report/'kit.md','README.md')
 for nm in ['results','method']:
  k='n1v5_'+nm+'.md';s=(report/(nm+'.md')).read_text().replace('../results/atg_e10_mixed/n1v5/','tables/').replace('tables/README.md','README.md').replace('tables/catalog.csv','metadata/catalog.csv').replace('../results/atg_e10_mixed/partition.csv','tables/partition.csv')
  s=re.sub(r'\[([^\]]+)\]\((algorithm|selection|n1v4_method|n1v4_results)\.md\)',r'\1',s)
  files[k]=s.encode()
 for cfg in ['encoder_lowdelay_nx2High.cfg','encoder_randomaccess_nx2High.cfg',*['per-sequence/'+z+'.cfg'for z in ('BQMall','Johnny','BasketballDrill','FourPeople','RaceHorsesC','BlowingBubbles','PartyScene')]]:
  reg(proj/'cfg'/cfg,'cfg/'+cfg)
 for pat in ('models/*.json','tables/*.csv','ledger/*.py','lab/*.h','lab/*.cpp','lab/*.inc','metadata/*.json','metadata/*.csv'):
  for z in sorted(root.glob(pat)):
   if z.name in ['bvi.json','inputs.json','er_features.csv']:continue
   reg(z,z.relative_to(root).as_posix())
 reg(d/'results/atg_e10_mixed/partition.csv','tables/partition.csv')
 for k in ('bvi','inputs'):
  a=rd(meta/(k+'.json'))
  for t,u in a.items():
   u['file']='archive/'+t+'/input.bin';u['log']='archive/'+t+'/enc.log'
  files['metadata/'+k+'.json']=json.dumps(a,ensure_ascii=False).encode()
 for nm in 'basis bdv5 build5 capture core cpu5 env5 expand fit held info5 kernel native pack package price5 prune query ratefit registry setup5 stage2 streams targets teacher test5 validation batch_identity'.split():
  reg(lab/(nm+'.py'),'lab/'+nm+'.py')
 files['lab/batch_test.py']=(lab/'batch_test.py').read_text().replace('Path("/home/zhy/videos")','Path.home()/"videos"').encode()
 with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  sums=[]
  for k,t in sorted(files.items()):
   b=t if isinstance(t,bytes)else t.read_bytes()
   if not k.endswith(('.zip','.xlsx','.pdf')):assert b'/home/zhy/'not in b and b'/mnt/e/'not in b,k
   z.writestr(k,b,compress_type=zipfile.ZIP_STORED if k.endswith(('.zip','.xlsx','.pdf'))else zipfile.ZIP_DEFLATED)
   sums.append(hashlib.sha256(b).hexdigest()+'  '+k)
  z.writestr('SHA256SUMS','\n'.join(sums)+'\n')
 with tempfile.TemporaryDirectory(dir=root)as tmp:
  with zipfile.ZipFile(f)as z:
   z.extractall(tmp)
   for fn in ('README.md','n1v5_results.md','n1v5_method.md'):
    for target in re.findall(r'\]\(([^)]+)\)',z.read(fn).decode()):
     if preview and target=='tables/timing.csv':continue
     assert target in z.namelist(),target
  subprocess.run([sys.executable,'-B','check.py'],cwd=tmp,check=True)
 log('verified',len(files),f.name,f.stat().st_size,sha(f))
if __name__=='__main__':kit('preview'in sys.argv)
