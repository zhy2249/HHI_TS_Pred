from workbook import *
from audit import audit,checkanchors
import statistics
def main():
 audit();checkanchors()
 methods=read(D/'methods.csv');pairs=read(D/'contrasts.csv');bits=read(D/'table_bits.csv');auditrows=read(D/'frozen_checks.csv');ts=read(R/'catalog.csv')
 assert [int(x['id']) for x in methods]==list(range(58)) and len({p['sps'] for p in methods})==58
 assert len(pairs)==len({(x['candidate'],x['reference'])for x in pairs})==75
 assert all(int(a['candidate'][:2])<58 and int(a['reference'][:2])<58 for a in pairs)
 assert len(auditrows)==23
 assert Counter(r['group'] for r in auditrows)==Counter({'1':5,'2':7,'3':11})
 for a in auditrows:
  test=methods[int(a['refit_control'])];mask=methods[int(a['refit_minus'])]
  assert test['group']==mask['group']==a['group'] and test['remove']=='none' and mask['remove']==a['drop']
  assert any(z['candidate']==test['run']and z['reference']==mask['run'] for z in pairs)
 assert len(bits)==791 and len({(a['group'],a['array'],a['array_index'])for a in bits})==791
 assert sum(a['changed_bit']!=''for a in bits)==219
 assert len(set((p['run'],p['case'])for p in read(D/'p0_points.csv')))==192
 for f in [D.parent/'ablation.md',D/'protocol.md']:
  for s in re.findall(r'\]\(([^)]+)\)',f.read_text()):assert (f.parent/s).is_file(),s
 print('Design link and pairing checks passed')
 with ZipFile(F)as zz:
  assert not zz.testzip()
  for fn in zz.namelist():ET.fromstring(zz.read(fn))
  worksheets=ET.fromstring(zz.read('xl/workbook.xml')).find('{*}sheets')
  assert len(worksheets)==11
  tables={}
  def cellvalue(x):
   st=x.find('.//{*}t')
   if st is not None:return st.text
   f=x.find('{*}f')
   if f is not None:return '='+f.text
   v=x.find('{*}v')
   if v is not None:return float(v.text)
  num=0
  for i,sheet in enumerate(worksheets,1):
   root=ET.fromstring(zz.read(f'xl/worksheets/sheet{i}.xml'))
   vv=root.find('{*}sheetData').findall('{*}row')
   rows=[[cellvalue(c)for c in r] for r in vv];assert all(len(v)==len(rows[2])for v in rows[3:])
   tables[sheet.attrib['name']]=rows[3:]
   print(sheet.attrib['name'],len(rows)-3)
   num+=len(root.findall('.//{*}f'))
  assert len(tables['时间记录'])==416 and len(tables['逐点计划'])==416
  assert len(tables['逐片录入'])==300 and len(tables['配对汇总'])==75 and num==1534,num
  assert len(tables['冻结诊断'])==368 and len(tables['模块对照'])==23
  for i,x in enumerate(tables['逐片录入'],4):
   assert all(v is None for v in x[5:8]);assert x[8]==f'=IF(COUNT(F{i}:H{i})=3,(6*F{i}+G{i}+H{i})/8,"")' and x[9]==f'=IF(COUNT(F{i}:H{i})=3,1,0)'
  for i,r in enumerate(tables['配对汇总'],4):
   for j,cfg in enumerate(['LB','RA']):
    actual=[x for x in tables['逐片录入'] if x[0]==r[1] and x[1]==cfg]
    assert {x[2]for x in actual}=={'BQMall','Johnny'}and len(actual)==2
    assert all(x[3:5]==r[2:4] for x in actual)
    formula=r[5+j]
    assert formula.count(f'$B{i},')==2 and formula.count('"'+cfg+'"')==2
    assert all(f'${k}$4:${k}$303' in formula for k in 'IJAB')
  # Independently aggregate earlier known direct curve records, without inserting them into the blank input cells.
  q=read(R/'curves.csv')
  for a in tables['历史基准']:
   rows=[x for x in q if (x['config'],x['variant'],x['anchor'])==tuple(a[:3])]
   assert len(rows)==2
   vv=statistics.mean((6*float(x['bd_y_pct'])+float(x['bd_u_pct'])+float(x['bd_v_pct']))/8 for x in rows)
   assert abs(vv-100*a[7])<1e-9
  assert len(tables['删除掩码'])==791
  for i,k in enumerate(list('VRMGXPHSFAK')+['T','N'],5):
   for t in read(D/'module_counts.csv'):
    if t['remove']!=k:continue
    masks=[int(x[i])for x in tables['删除掩码']if x[0]==int(t['group'])]
    assert sum(x.bit_count()for x in masks)==int(t['removed_slots'])
    assert sum(bool(x) for x in masks)==int(t['affected_tables'])
    assert sum(1<<(6-x.bit_count()) for x in masks)==int(t['free_cells'])
  print('Workbook checked',num,'formulas',len(tables['历史基准']),'archived comparisons, all source masks')
if __name__=='__main__':main()
