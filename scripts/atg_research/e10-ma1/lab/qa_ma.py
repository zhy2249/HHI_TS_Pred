from core import *
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
stage=root/'delivery/MA1'
def book():
 ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
 with zipfile.ZipFile(root/'MA1-results.xlsx')as z:
  assert not z.testzip()
  sh=ET.fromstring(z.read('xl/workbook.xml')).find(ns+'sheets')
  labels=[r.attrib['name']for r in sh]
  assert labels=='组合总览 LB分族 RA分族 组合详情 分族详情 受限重训 受限对照 全部对照 逐片四点 解码时间 查表与存储 实际码量 逐点替换 宏与身份 语法族 样本分区'.split(),labels
  fidx={(a['cfg'],a['group'],int(a['family'])):a for a in rows(tables/'families.csv')}
  for i,l in enumerate(labels,1):
   doc=ET.fromstring(z.read('xl/worksheets/sheet'+str(i)+'.xml'))
   assert doc.find(ns+'autoFilter')is not None
   for q in doc.iter(ns+'c'):assert 0<=int(q.get('s'))<15
   if l in ['LB分族','RA分族']:
    for j in range(20):
     for k,c in enumerate('CDEFGH'):
      t=fidx[l[:2],str(1+k%3),j]
      cell=doc.find('.//'+ns+'c[@r="'+c+str(j+4)+'"]')
      if int(t['eligible_tables']):
       key=('solo_'if k<3 else'loss_')+'bd_611_pct'
       assert abs(float(cell.find(ns+'v').text)*100-float(t[key]))<1e-9
      else:assert ''.join(cell.itertext())=='无表'
   if l in ('组合详情','受限对照'):
    r=rows(tables/('bundles.csv'if l=='组合详情'else'restricted.csv'))
    for j,t in enumerate(r,4):
     for c,key in [('D','bd_611_pct'),('I'if l=='组合详情'else'J','time_pct')]:
      cell=doc.find('.//'+ns+'c[@r="'+c+str(j)+'"]')
      assert abs(float(cell.find(ns+'v').text)*100-float(t[key]))<1e-9,(l,c,j,key)
   for key,count in [('组合总览',24),('分族详情',120),('受限重训',33),('实际码量',2832),('逐点替换',7264),('解码时间',358),('宏与身份',177)]:
    if l==key:assert len(doc.find(ns+'sheetData'))==count+3
 print('16 sheets, 240 family results and 114 timing and gain pairs verified')
def archive():
 for p in [stage/'README.md',*list((stage/'docs').rglob('*.md'))]:
  for link in re.findall(r'\]\(([^)]*)\)',p.read_text()):
   if link.startswith(('http:','https:','#')):continue
   assert (p.parent/link.split('#')[0]).exists(),(p,link)
 with zipfile.ZipFile(root/'source.zip')as z:
  assert all(t.startswith('source/')for t in z.namelist())
  files=[n for n in z.namelist()if not n.endswith('/')]
  assert len(files)==324
  for f in files:assert z.read(f)==(stage/'HHI'/f).read_bytes()
 with TemporaryDirectory(dir=root/'tests')as tmp:
  tmp=Path(tmp)
  with zipfile.ZipFile(root/'MA1-package.zip')as z:z.extractall(tmp)
  d=tmp/'MA1'
  assert not list(d.rglob('*.key')) and not list(d.rglob('*.cmt'))
  subprocess.run(['sha256sum','--check','--quiet','SHA256SUMS'],cwd=d,check=True)
  def py(*a):
   r=subprocess.run([sys.executable,'-B',*a],cwd=d,text=True,stdout=subprocess.PIPE,check=True)
   print(r.stdout.splitlines()[-1][:90])
  py('lab/verify_ma.py')
  py('lab/select_ma.py','G2_B7',tmp/'selector')
  defs=(tmp/'selector/source/Lib/CommonLib/TypeDef.h').read_text()
  assert '#define JVET_BJUT_ATG_E10 2\n'in defs and '#define JVET_BJUT_ATG_MA1 57\n'in defs
  py('lab/reproduce_ma.py','export',tmp/'export')
  k='LB_BQMall_s64_f32_q37'
  (tmp/'media').mkdir()
  f=Path(rd(meta/'inputs.json')[k]['file'])
  (tmp/'media'/(k+'.bin')).symlink_to(f)
  py('lab/reproduce_ma.py','replay',tmp/'replay','--group','2','--case',k,'--input-dir',tmp/'media','--traces',root/'traces','--events',root.parent/'e10-st2/traces')
  subprocess.run(['node','lab/check.cjs','MA1.html'],cwd=d,check=True)
 print('package, export and replay verified')
if __name__=='__main__':book();archive()
