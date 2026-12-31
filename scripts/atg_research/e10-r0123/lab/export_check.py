"""Regenerate the two C++ prediction files from frozen model descriptions in a scratch directory."""
from pathlib import Path
import sys,zipfile,tempfile,os,re
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'lab'))
import generate as g
with tempfile.TemporaryDirectory()as scratch,zipfile.ZipFile(base/'ER1-R2-R3-source.zip')as z:
 g.cm=Path(scratch)
 g.meta=g.tables=g.cm
 g.shutil.copyfile(base/'tables/features.csv',g.cm/'features.csv')
 g.shutil.copyfile(base/'tables/capture.csv',g.cm/'capture.csv')
 (g.cm/'ERFields.h').write_bytes(z.read('source/Lib/CommonLib/ERFields.h'))
 g.export()
 for fn in ('ERLite.inl','ERForest.inl'):
  assert (g.cm/fn).read_bytes()==z.read('source/Lib/CommonLib/'+fn)
 for fn in ('banks','selection','field_use','resources','open_validation'):
  assert (g.cm/(fn+'.csv')).read_bytes()==(base/'tables'/(fn+'.csv')).read_bytes()
with zipfile.ZipFile(base/'ER1-R1-source.zip')as z:
 source=z.read('source/Lib/CommonLib/E10Models.inl').decode()
 for j,old,nm in [(1,'weights','vrm'),(2,'coeff','w1'),(3,'joint','joint4'),(3,'fullScore','joint8')]:
  for role in ('legacy','bvi'):
   data=(base/'models'/f'{role}{j}.inl').read_text()
   pattern=r'alignas\(64\)[^\n]+? '+nm+r'\[\d+\]\[\d+\] = \{\n.*?\n\};'
   assert re.search(pattern,data,re.S)[0].replace(' '+nm+'[',' '+old+'[') in source
print('Re-generated ERForest and ERLite, matched both source headers, 5 tables and all legacy/BVI data arrays.')
