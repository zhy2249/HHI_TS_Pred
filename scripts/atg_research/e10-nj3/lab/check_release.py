from core import *
import tempfile
dst=root/'release'
with tempfile.TemporaryDirectory(dir=root/'work')as t:
 dr=Path(t);base=dr/'HHI'
 with zipfile.ZipFile(dst/'NJ3-HHI.zip')as z:z.extractall(dr)
 with zipfile.ZipFile(dst/'source.zip')as z:z.extractall(dr/'source_only')
 paths=sorted(q.relative_to(base)for q in (base/'source').rglob('*')if q.is_file())
 assert len(paths)==324 and set(paths)=={q.relative_to(dr/'source_only')for q in (dr/'source_only').rglob('*')if q.is_file()}
 for q in paths:assert sha(base/q)==sha(dr/'source_only'/q)==sha(proj/q)
 log('archives',len(paths),'identical',base)
 with (root/'log/rebuild').open('w')as fout:
  subprocess.run(['make','-j'],cwd=base,env=dict(os.environ,HHI_JOBS='4'),check=True,stdout=fout,stderr=subprocess.STDOUT)
 rel=base/'bin/release';res=[]
 for a in ('EncoderApp','DecoderApp','DecoderAnalyserApp','CabacTraining','SEIRemovalApp','parcat'):
  app=rel/a;assert app.is_file()
  res.append(dict(target=a,original=sha(proj/'bin/release'/a),rebuild=sha(app)))
 log('built',len(res))
 for tag in ['LB','RA']:
  old=root/'native/S-45'/tag
  if tag=='LB':
   args=[a.replace(str(proj),str(base)) for a in rd(old/'enc.cmd')[3:]]
   run(args,dr,'recode',0)
   assert sha(dr/'v.bin')==sha(old/'v.bin') and sha(dr/'rec.yuv')==sha(old/'rec.yuv')
  for a in (['DecoderApp','DecoderAnalyserApp']if tag=='LB'else['DecoderApp']):
   s=tag+a
   run([rel/a,'-b',old/'v.bin','-o',s+'.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],dr,s,0)
   z=(dr/(s+'.log')).read_text()
   assert 'mode=30 identity=0xAB1E'in z and z.count('(OK)')==(5 if tag=='LB' else 41)
   assert sha(dr/(s+'.yuv'))==sha(old/'rec.yuv')
   log('recon',s,sha(old/'rec.yuv'))
 write(tables/'rebuild.csv',res)
 log('archives validated')
