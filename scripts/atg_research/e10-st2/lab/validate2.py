from core import *
from xml.etree import ElementTree as ET
from tempfile import TemporaryDirectory
stage=root/'deliver/ST2'
def checks():
 q=root/'builds/universal'
 lib=q/'build/vscode-r/source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
 args=sum([shlex.split(t.split(' = ')[1])for t in lib.read_text().splitlines()if re.match(r'CXX_(DEFINES|INCLUDES|FLAGS) = ',t)],[])
 f=q/'source/Lib/CommonLib/Contexts.cpp'
 ck=[]
 for mask,g,ok in [(1,12,1),(4,2,1),(15,19,1),(0,0,0),(16,-1,0),(1,20,0),(15,-2,0)]:
  r=subprocess.run(['g++',*args,'-fsyntax-only','-DJVET_BJUT_ATG_E10_ST2='+str(mask),'-DJVET_BJUT_ATG_E10_ST2_SCOPE='+str(g),f],text=True,stderr=subprocess.PIPE)
  assert (not r.returncode)==bool(ok),r.stderr[-380:]
  if not ok:assert 'Invalid ST2 selection'in r.stderr
  ck.append(dict(mask=mask,scope=g,exit=r.returncode,expected='accept'if ok else'reject'))
 write(tables/'guards.csv',ck)
 print('macro checks',len(ck))
def workbook():
 ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
 with zipfile.ZipFile(root/'ST2-results.xlsx')as z:
  assert not z.testzip()
  sheets=ET.fromstring(z.read('xl/workbook.xml')).find(ns+'sheets')
  labels=[s.attrib['name']for s in sheets]
  assert labels=='总览 LB收益 LB解码 RA收益 RA解码 逐项明细 计算与模型 信息采集 直接对照 逐片四点 八种背景 资源全表 解码计时 逐点码率 逐点替换 冻结模型 信息定义 语法编号 样本划分'.split()
  matrix={(x['cfg'],int(x['scope']),x['source']):x for x in rows(tables/'matrix.csv')}
  for i,n in enumerate(labels,1):
   w=ET.fromstring(z.read('xl/worksheets/sheet'+str(i)+'.xml'))
   assert w.find(ns+'autoFilter')is not None and len(w.find(ns+'sheetData'))>4
   for cell in w.iter(ns+'c'):assert 0<=int(cell.get('s'))<15
   if n in ('LB收益','RA收益','LB解码','RA解码'):
    for j in range(20):
     for k,col in enumerate('CDEFGHIJ'):
      key=n[:2],j,'HSPF'[k%4];v=matrix[key]
      h=('solo_'if k<4 else'marg_')+('bd_611_pct' if n.endswith('收益')else'cpu_pct')
      cell=w.find('.//'+ns+'c[@r="'+col+str(j+4)+'"]')
      if v['support']=='active':assert abs(float(cell.find(ns+'v').text)*100-float(v[h]))<1.e-8
      else:assert ''.join(cell.itertext())=='无输入'
   if n=='逐项明细':assert len(w.find(ns+'sheetData'))==163
   if n=='逐点码率':assert len(w.find(ns+'sheetData'))==5059
   if n=='逐点替换':assert len(w.find(ns+'sheetData'))==6387
 print('19 worksheets, 640 matrix cells and 11,440 point records verified')
def links():
 for p in [stage/'README.md',*list((stage/'docs').rglob('*.md'))]:
  for href in re.findall(r'\]\(([^)]*)\)',p.read_text()):
   if href.startswith(('http://','https://','#')):continue
   path=p.parent/href.split('#')[0];assert path.is_file() or path.is_dir(),(p,href)
def verify_archive():
 workbook();links()
 with zipfile.ZipFile(root/'source.zip')as z:
  assert len(z.namelist())==327 and not z.testzip()
  for nm in z.namelist():
   assert nm.startswith('source/') and z.read(nm)==(stage/'HHI'/nm).read_bytes()
 with TemporaryDirectory(dir=root/'tests')as temp:
  tmp=Path(temp)
  with zipfile.ZipFile(root/'ST2-package.zip')as z:z.extractall(tmp)
  dst=tmp/'ST2'
  assert not list(dst.rglob('*.key'))
  subprocess.run(['sha256sum','--check','--quiet','SHA256SUMS'],cwd=dst,check=True)
  def py(*a):
   r=subprocess.run([sys.executable,'-B',*a],cwd=dst,text=True,stdout=subprocess.PIPE,check=True)
   print(r.stdout.splitlines()[-1][:100])
  py('lab/verify2.py')
  py('lab/repro2.py','export',tmp/'export')
  py('lab/select2.py','8','10',tmp/'selected')
  doc=(tmp/'selected/source/Lib/CommonLib/TypeDef.h').read_text()
  assert '#define JVET_BJUT_ATG_E10_ST2 8\n'in doc and '#define JVET_BJUT_ATG_E10_ST2_SCOPE 10\n'in doc
  k='LB_BQMall_s64_f32_q37'
  (tmp/'inputs').mkdir()
  raw=Path(rd(meta/'inputs.json')[k]['file'])
  (tmp/'inputs'/(k+'.bin')).symlink_to(raw)
  py('lab/repro2.py','replay',tmp/'rerun','--input-dir',tmp/'inputs','--events-dir',root/'traces','--case',k)
  subprocess.run(['node','lab/checkjs.cjs','ST2.html'],check=True,cwd=dst)
  print('verified portable package, source and matching replay')
if __name__=='__main__':
 if 'guards'in sys.argv:checks()
 else:verify_archive()
