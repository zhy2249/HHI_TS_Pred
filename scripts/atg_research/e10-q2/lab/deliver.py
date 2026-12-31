from kit import *
import report,workbook
from xml.etree import ElementTree as ET
def sources():
 assert len(get('proof'))==64
 result=idx(get('direct'),'trial','ref','scope','cfg')
 for m0 in menu[:7]:
  for r in q1('direct'):
   if r['trial']==m0['origin']and r['ref']=='Current':
    for c in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']:assert abs(float(r[c])-float(result[m0['name'],'Current',r['scope'],r['cfg']][c]))<1e-9
 for r in get('proof'):
  k=r['case'];w=root/'work'/k
  assert sha(w/'price.csv')==r['price']and sha(w/'pack.dat.csv')==r['access']
  assert sha(dest('R-F',k))==ref0['Full',k]['digest']if k in main else r['inverse']=='ok'
 for z in get('changes'):assert sha(proj/z['file'])==z['after']
 assert (release/'NJ3-Q2-HHI.zip').is_file()
 for q in get('packages'):assert sha((B/'release' if 'NJ3-Q1'in q['name']else release)/q['name'])==q['sha256']
def bookcheck():
 with zipfile.ZipFile(release/'NJ3-Q2.xlsx')as z:
  assert not z.testzip();n=0
  for k in z.namelist():
   if not k.endswith('.xml'):continue
   tree=ET.fromstring(z.read(k))
   if k.startswith('xl/worksheets/'):
    n+=1;items=tree.findall('.//{*}row');assert len(items)>3
    assert not tree.findall('.//{*}f')
    if n==1:
     assert len(items)==35
     arr=[q for q in get('key')if q['variant']in ('R','S','K','V')]
     for q,l in zip(arr,items[3:]):
      cell=l.findall('{*}c');assert ''.join(cell[0].itertext())==q['variant']
      for j,c in [(6,'main'),(7,'main_delta'),(8,'extended'),(9,'extended_delta'),(10,'cpu'),(11,'vs_parent')]:
       assert abs(float(cell[j].find('{*}v').text)*100-float(q[c]))<1e-10
  assert n==16
def packdata():
 f=root/'work/analysis'
 for sub in ('lab','ledger','csv','metadata','models','observer'):(f/sub).mkdir(exist_ok=True,parents=True)
 for name in ['NJ3-Q2.md','NJ3-Q2.xlsx','Handoff.md']:shutil.copyfile(release/name,f/name)
 for name in ['plan.md','USAGE.md']:shutil.copyfile(root/name,f/name)
 for q in (root/'ledger').glob('*.py'):shutil.copyfile(q,f/'ledger'/q.name)
 for q in sorted(tables.iterdir()):
  if q.suffix not in ('.csv','.json')or q.stem.startswith('main_')or q.stem in ('pilot','dev2','dev3','final2','final3','screen2','screen3','focused2','focused3','dev','screen')or q.stem.startswith(('dev2_','dev3_')):continue
  assert not re.search(r'/(home|mnt|tmp)/',q.read_text()),q
  shutil.copyfile(q,f/'csv'/q.name)
 for q in lab.iterdir():
  if q.name in ('refit.py','recheck.py'):shutil.copyfile(q,f/q.name);continue
  if q.name in ['publish.py','deliver.py','refprep.py','checkpoint.py']:continue
  if q.is_file()and q.suffix in ('.cpp','.py','.h','.inc','.hpp','.in'):shutil.copyfile(q,f/'lab'/q.name)
 for q in meta.iterdir():
  if q.name=='clock_boot':continue
  if q.is_file():put(f/'metadata'/q.name,q.read_text().replace(str(root)+'/',''))
 for q in models.iterdir():
  if q.is_file()and not q.suffix:shutil.copyfile(q,f/'models'/q.name)
 for q in (root/'work/observe').iterdir():
  if q.suffix in ('.cpp','.inl'):shutil.copyfile(q,f/'observer'/q.name)
 for s in ['N4_final_Wide','N5_final_Free']:shutil.copyfile(T/'models'/s,f/'models'/s)
 shutil.copyfile(proj/'COPYING',f/'COPYING')
 put(f/'README.md','''# NJ3-Q2 结果与复算

建议先看 NJ3-Q2.md、NJ3-Q2.xlsx 的 01、02、03、05、16 页。正常编解码使用单独提供的 NJ3-Q2-HHI.zip，或在对应 NJ3-Q1 工程内替换 source.zip。默认完整方案为 508。USAGE.md 列出 386、508、517、567 和两族独立开关。原始视频、码流、事件文件及二进制程序不在此包中。

## 无需编解码的复核

解压到独立目录，执行 `python3 -B recheck.py`。Python 标准库和随包 ledger 即可复算。不要使用 -O。先验哈希，再核对 221 个身份、14,144 个点、四点曲线、单 QP 替换、双族增量、主窗外表现、时间、训练分区和权值。SHA256SUMS 排除清单自身。

## 使用原有事件复训

下面两条命令任选一条，使用未存在的输出目录。验证环境为 Ubuntu x86-64、g++ 11.4、Python 3。使用单进程。输入不匹配会停止，避免将其他训练集的结果误当成复现。

```bash
python3 -B refit.py --raw /path/to/e10-q2/raw --out ./refit_raw
python3 -B refit.py --wire /path/to/e10-q2/wire --out ./refit_wire
```

- raw 的每个子目录名称为 csv/inputs.csv 中的 case，g2.dat 与 g3.dat 分别是 Q06 和 Q14 的采集结果。默认重学八批候选条件并核对每批指纹，用已冻结条件投影，再核对全部 274 个投影文件。wire 直接从投影开始。程序重新编译训练器，按设计和定稿顺序从中性权值拟合 S、K、V。可加 `--models K` 仅复训 K。异平台浮点运算可能影响选址。完整数据文件在本轮本地目录，不包含在压缩包。
- models 为文本模型。首行为族内编号、短档表数、位宽和表数。每表一行，依次为地址索引、四个任务系数、步长、零点、64 个无符号值。每个家族的编号 2 指 Q06，3 指 Q14。任务从 0 开始，显示编号从 1 开始。csv/banks.csv 的 id 是模型库索引，独立于宏号。
- observer 是只读训练采集使用的四个覆盖源文件。复刻采集需使用原 NJ3-Q1 的独立构建副本及原 Current 输入。按 lab/observe.py 中的编译链接方法重编三个对象，先于原静态库链接，E10Models.inl 与 Contexts.cpp 同目录。每个训练 case 在独立目录写入 csv/wire.csv 对应的 training.seed，按 lab/capture.py 运行采集器。不要将该覆盖层放入正常工程。测试点不写 seed，所有事件保留。
- lab、metadata 是实际研究过程的源文件快照。lab 下涉及工程路径的脚本依赖原有 NJ3-Q1、R1 等实验。独立复核入口为顶层的 recheck.py 和 refit.py。原生解码不需要任何研究脚本。

## 数据范围

- csv/key.csv 包括主要结论，n 与 weight_B 为实际启用版本的物理表和权值。只更换一种族与先后次序看 increment.csv。joint.csv 区分对 Current、原两族、507 和 386。parts.csv 为每个族的子任务。outside.csv 排除主窗两片。各窗口重叠部分不重复统计。
- points.csv、curves.csv 和 direct.csv 分别为逐点、逐片、配置汇总。每段计入身份信令，同一重建使用相同 PSNR。qp.csv 和 qp_mean.csv 为单点敏感性，不能相加。访问量使用活动事件实测。cpu.csv、schedule.csv 和 timing.csv 含所有计时、预热和汇总，iterations.csv 与 elapsed.csv 为逐轮和逐点。native.csv 的时间仅作一致性运行记录。
- 训练开发参考 inputs、features、dictionary、dev_summary、choices、locked、final、repeat。冻结后用于短窗评估的 CTC 输入记录于 validation、cases。文件为 CSV。源表的 SHA-256 保留在对应记录中。
'''.replace(chr(164),chr(96)))
 use=[(str(t.relative_to(f)),t)for t in sorted(f.rglob('*'))if t.is_file()and t.name!='SHA256SUMS']
 for n,t in use:
  if t.suffix!='.xlsx':assert not re.search(rb'/(?:home/zhy|mnt/[a-z])/|BEGIN (?:RSA |EC )?PRIVATE KEY',t.read_bytes()),n
 put(f/'SHA256SUMS',''.join(sha(t)+'  '+n+'\n'for n,t in use))
 make_zip(release/'NJ3-Q2-results.zip',use+[('SHA256SUMS',f/'SHA256SUMS')])
 with tempfile.TemporaryDirectory(dir=root/'work')as td:
  with zipfile.ZipFile(release/'NJ3-Q2-results.zip')as z:z.extractall(td)
  subprocess.run([sys.executable,'-B','recheck.py'],cwd=td,check=True)
 put(release/'SHA256SUMS',''.join(sha(f)+'  '+f.name+'\n'for f in sorted(release.iterdir())if f.is_file()and f.name!='SHA256SUMS'))
if __name__=='__main__':
 sources();report.make();workbook.make();bookcheck()
 if 'preview'not in sys.argv:packdata()
