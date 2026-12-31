from kit import *
import report,workbook
from xml.etree import ElementTree as ET
def sources():
 assert len(get('proof'))==64
 result=idx(get('direct'),'trial','ref','scope','cfg')
 for r in rows(T/'supplement386/direct.csv'):
  if r['ref']=='Current':
   for c in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']:assert abs(float(r[c])-float(result['Full','Current',r['scope'],r['cfg']][c]))<1e-9
 for r in get('proof'):
  k=r['case'];assert sha(root/'work'/k/'rates.csv')==r['table']
  assert sha(dest('Full',k))==r['original']
 for z in get('changes'):assert sha(proj/z['file'])==z['after']
 assert (release/'NJ3-Q1-HHI.zip').is_file()
def bookcheck():
 from collections import Counter
 with zipfile.ZipFile(release/'NJ3-Q1.xlsx')as z:
  assert not z.testzip();n=0
  for k in z.namelist():
   if not k.endswith('.xml'):continue
   tree=ET.fromstring(z.read(k))
   if k.startswith('xl/worksheets/'):
    n+=1;items=tree.findall('.//{*}row');assert len(items)>3
    assert not tree.findall('.//{*}f')
    if n==1:
     assert len(items)==14
     for i,l in enumerate(items[3:]):
      cell=l.findall('{*}c');q=qlabel(F[i]);assert ''.join(cell[0].itertext())==q
      row=idx(get('key'),'name','cfg')[q,'LB']
      assert abs(float(cell[6].find('{*}v').text)*100-float(row['solo']))<1.e-11
  assert n==13
def packdata():
 f=root/'work/analysis'
 for sub in ('lab','ledger','csv','metadata'):(f/sub).mkdir(exist_ok=True,parents=True)
 for name in ['NJ3-Q1.md','NJ3-Q1.xlsx','Handoff.md']:shutil.copyfile(release/name,f/name)
 for name in ['plan.md','USAGE.md']:shutil.copyfile(root/name,f/name)
 for q in (root/'ledger').glob('*.py'):shutil.copyfile(q,f/'ledger'/q.name)
 for q in sorted(tables.iterdir()):
  if q.suffix not in ('.csv','.json'):continue
  assert not re.search(r'/(home|mnt|tmp)/',q.read_text())
  shutil.copyfile(q,f/'csv'/q.name)
 for q in lab.iterdir():
  if q.name=='recheck.py':shutil.copyfile(q,f/q.name);continue
  if q.name in ['publish.py','deliver.py']:continue
  if q.is_file()and q.suffix in ('.cpp','.py','.h','.inc','.hpp','.in'):shutil.copyfile(q,f/'lab'/q.name)
 for q in meta.iterdir():
  if q.is_file():shutil.copyfile(q,f/'metadata'/q.name)
 shutil.copyfile(proj/'COPYING',f/'COPYING')
 put(f/'README.md','''# NJ3-Q1 结果和复算

从 NJ3-Q1.md 开始阅读。NJ3-Q1.xlsx 的 13 个工作表涵盖分族、组合、复用窗口、成本、时间、开关与分量。可在解压根目录执行 `python3 -B recheck.py`，使用 Python 标准库和随包 ledger 复核汇总，不调用编码器或解码器。SHA256SUMS 包括除清单自身之外的文件。

## 数据查询

- csv/key.csv 是分族主表，连同 modes.csv、aliases.csv 定义身份。case 从 cases.csv 关联 points.csv。共 64 个历史点，每点 53 条记录，计入实验标识，保留逐点原码流与新文件 SHA-256、基准速率和复用 PSNR。
- direct.csv 和 curves.csv 为配置汇总和逐片直接比较。decomp.csv 中 solo 对 Current，same_header 对 Empty，add_N 为 N+Qxx 对 N，last_Q 为 Q 对 Q-Qxx，last_Full 为 Full 对 Full-Qxx，remove 为相反方向。每个参照均重算四点。主、补、追加、扩展按不同位置保存，LBC、LBE、LB7、RAC 复用其中部分样本。qp.csv 和 qp_mean.csv 为只替换单个 QP 的敏感性分析。
- access.csv、detail.csv、family_by_case.csv、resources.csv 为命中和逻辑访问量。detail.csv 族内名义费用不能作为对应上下文的实际编码收益。CPU 原始记录与同核轮换顺序在 cpu.csv 与 schedule.csv。参考取 Current、Internal、Previous 等，定义见报告。rounds.csv 与 elapsed.csv 用于查波动和逐点。
- lab 和 metadata 是本轮研究流程快照。再次收集轨迹或重放码流需要原项目的既有输入与模型。解压结果包可独立复算表格。正常编解码使用 NJ3-Q1-HHI.zip，或在同版本宿主上替换 source.zip。训练数据、原视频、码流及可执行程序未重复打包。''')
 use=[(str(t.relative_to(f)),t)for t in sorted(f.rglob('*'))if t.is_file()and t.name!='SHA256SUMS']
 put(f/'SHA256SUMS',''.join(sha(t)+'  '+n+'\n'for n,t in use))
 make_zip(release/'NJ3-Q1-results.zip',use+[('SHA256SUMS',f/'SHA256SUMS')])
 with tempfile.TemporaryDirectory(dir=root/'work')as td:
  with zipfile.ZipFile(release/'NJ3-Q1-results.zip')as z:z.extractall(td)
  subprocess.run([sys.executable,'-B','recheck.py'],cwd=td,check=True)
 put(release/'SHA256SUMS',''.join(sha(f)+'  '+f.name+'\n'for f in sorted(release.iterdir())if f.is_file()and f.name!='SHA256SUMS'))
if __name__=='__main__':
 sources();report.make();workbook.make();bookcheck();packdata()

