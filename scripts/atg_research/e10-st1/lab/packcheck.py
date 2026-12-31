from core import *
from xml.etree import ElementTree as ET
from tempfile import TemporaryDirectory
stage=root/'ST1_release'
def checkbook(path,final=False):
 v='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
 with zipfile.ZipFile(path)as z:
  assert not z.testzip()
  book=ET.fromstring(z.read('xl/workbook.xml'))
  tab=[s.attrib['name']for s in book.find(v+'sheets')]
  assert len(set(tab))==len(tab)==(15 if final else 13)
  def number(n,row,col):
   x=ET.fromstring(z.read('xl/worksheets/sheet'+str(tab.index(n)+1)+'.xml')).find('.//'+v+'c[@r="'+col+str(row)+'"]/'+v+'v')
   assert x is not None
   return float(x.text)
  def test(n,r,c,expected):
   assert abs(number(n,r,c)*100-float(expected))<1.e-8,(n,r,c)
  allrows=rows(tables/'mean.csv')
  for j,me in enumerate(codes[1:],4):
   for cfg,c in [('LB','C'),('RA','D')]:
    t=next(t for t in allrows if t['cfg']==cfg and t['method']==me)
    test('独立收益',j,c,t['bd_611_pct'])
  for i,a in enumerate(rows(tables/'shortlist.csv'),4):
   test('定向验证',i,'G',a['val_bd611_pct'])
  for j,n in enumerate(tab,1):
   w=ET.fromstring(z.read('xl/worksheets/sheet'+str(j)+'.xml'))
   assert w.find(v+'autoFilter') is not None and len(w.find(v+'sheetData'))>4
   for cell in w.iter(v+'c'):
    assert 0<=int(cell.get('s'))<15
  assert len(ET.fromstring(z.read('xl/styles.xml')).find(v+'cellXfs'))==15
  print('workbook OK',len(tab))
def links(path):
 for t in path.rglob('*.md'):
  if t.name=='README.md' and t.parent==stage/'HHI':continue
  if (stage/'HHI')in t.parents:continue
  for f in re.findall(r'\]\(([^)]*)\)',t.read_text()):
   if f.startswith(('https://','http://','#')):continue
   assert (t.parent/f.split('#')[0]).is_file()or(t.parent/f.split('#')[0]).is_dir(),(t,f)
def main():
 checkbook(root/'ST1-results.xlsx',True)
 links(stage)
 with zipfile.ZipFile(root/'source.zip')as z:
  assert len(z.namelist())==326 and all(t.startswith('source/') for t in z.namelist())
  for t in z.namelist():assert z.read(t)==(stage/'HHI'/t).read_bytes()
 with TemporaryDirectory(dir=root/'tests')as tmp:
  with zipfile.ZipFile(root/'ST1-package.zip') as z:z.extractall(tmp)
  a=Path(tmp)/'ST1'
  subprocess.run(['sha256sum','-c','--quiet','SHA256SUMS'],cwd=a,check=True)
  for command in [['lab/verify.py'],['lab/reproduce.py','export',str(Path(tmp)/'fresh')],['lab/select_st.py','S_split01',str(Path(tmp)/'smoke')]]:
   r=subprocess.run([sys.executable,'-B',*command],cwd=a,text=True,stdout=subprocess.PIPE,check=True)
   print(r.stdout.splitlines()[-1][:96])
  scan=(Path(tmp)/'smoke/source/Lib/CommonLib/TypeDef.h').read_text()
  assert '#define JVET_BJUT_ATG_E10_ST1 2\n'in scan and '#define JVET_BJUT_ATG_E10_ST1_SCOPE 20\n'in scan
  assert not list(a.rglob('*.key'))
  assert len(list((a/'HHI/cfg').rglob('*.cfg')))==10
 print('archive OK')
if __name__=='__main__':main()
