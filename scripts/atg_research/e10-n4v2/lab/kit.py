from params import *
import tempfile
pub=root/'release'
def kit(preview):
 f=pub/'N4-kit.zip';files={}
 def reg(f,key=None):
  k=key or f.name;assert k not in files
  files[k]=f
 for fn in ('N4-L63-source.zip','N4-V2-source.zip'):reg(pub/fn)
 if not preview:
  for ext in ('pdf','xlsx','html'):reg(pub/('N4.'+ext))
 reg(proj/'Makefile')
 reg(lab/'check.py')
 reg(root/'report/kit.md','README.md')
 for name0 in ('method','results'):
  f0=root/'report'/(name0+'.md')
  s=f0.read_text().replace('../results/atg_e10_mixed/n4v2/','tables/').replace('tables/README.md','README.md').replace('tables/catalog.csv','metadata/catalog.csv')
  s=re.sub(r'\[([^\]]+)\]\((nx_method|nx_results|er1_results|er1_method)\.md\)',r'\1',s)
  files['n4v2_'+name0+'.md']=s.encode()
 for cf0 in ['encoder_lowdelay_nx2High.cfg','encoder_randomaccess_nx2High.cfg','per-sequence/BQMall.cfg','per-sequence/Johnny.cfg','per-sequence/RaceHorsesC.cfg']:reg(proj/'cfg'/cf0,'cfg/'+cf0)
 for g in ('models/*.json','tables/*.csv','metadata/weight*.txt','ledger/*.py','lab/*.cpp','lab/*.inc','lab/*.inl','lab/*.h','lab/high.sh'):
  for t in sorted(root.glob(g)):reg(t,t.relative_to(root).as_posix())
 for nm in ('catalog.csv','frozen.json','compact.json','example.json','release.json','replay.json'):reg(meta/nm,'metadata/'+nm)
 for n0 in ('bvi','inputs'):
  d0=rd(meta/(n0+'.json'))
  for k,q in d0.items():
   q['file']='archive/'+k+'/input.bin';q['log']='archive/'+k+'/enc.log'
  files['metadata/'+n0+'.json']=json.dumps(d0,ensure_ascii=False).encode()
 for n0 in 'core params collect observer train low dense export compact finalbuild price pack streams measure native event stats query bd batch_identity'.split():
  reg(lab/(n0+'.py'),'lab/'+n0+'.py')
 files['lab/batch_test.py']=(lab/'batch_test.py').read_text().replace('Path("/home/zhy/videos")','Path.home()/"videos"').encode()
 with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  sums=[]
  for k,data in sorted(files.items()):
   b=data if isinstance(data,bytes)else data.read_bytes()
   if not k.endswith(('.zip','.xlsx','.pdf')):assert b'/home/zhy/'not in b and b'/mnt/e/'not in b,k
   z.writestr(k,b,compress_type=zipfile.ZIP_STORED if k.endswith(('.zip','.xlsx','.pdf'))else zipfile.ZIP_DEFLATED)
   sums.append(hashlib.sha256(b).hexdigest()+'  '+k)
  z.writestr('SHA256SUMS','\n'.join(sums)+'\n')
 with tempfile.TemporaryDirectory(dir=root)as tmp:
  with zipfile.ZipFile(f)as z:
   z.extractall(tmp)
   for fn in ('README.md','n4v2_results.md','n4v2_method.md'):
    for target in re.findall(r'\]\(([^)]+)\)',z.read(fn).decode()):
     assert target in z.namelist(),target
  subprocess.run([sys.executable,'-B','check.py'],cwd=tmp,check=True)
 log('verified',len(files),f.name,f.stat().st_size,sha(f))
if __name__=='__main__':kit('preview'in sys.argv)
