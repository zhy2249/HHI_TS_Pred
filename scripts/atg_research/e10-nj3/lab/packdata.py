from packages import *
import ast
def collect():
 dr=release/'analysis'
 for nm in ('metadata','csv','models','ledger','lab'):(dr/nm).mkdir(exist_ok=True,parents=True)
 for f in ['Handoff.md','NJ3.md','NJ3.xlsx']:shutil.copyfile(release/f,dr/f)
 assert '待核验'not in(dr/'NJ3.md').read_text()
 shutil.copyfile(root/'plan.md',dr/'plan.md');shutil.copyfile(lab/'recheck.py',dr/'recheck.py')
 shutil.copyfile(proj/'COPYING',dr/'COPYING')
 for f in sorted(tables.glob('*')):
  if f.suffix not in ('.csv','.json') or f.name.startswith('preview_'):continue
  dest=dr/'csv'/f.name
  if '/home/'in f.read_text()or'/mnt/'in f.read_text():raise RuntimeError(f)
  shutil.copyfile(f,dest)
 for t in (root/'ledger').glob('*.py'):shutil.copyfile(t,dr/'ledger'/t.name)
 for t in sorted(models.iterdir()):
  if t.is_file():shutil.copyfile(t,dr/'models'/t.name)
 for t in meta.iterdir():
  if t.suffix=='.list' and t.name in ('net.list','diag.list'):put(dr/'metadata'/t.name,t.read_text().replace(str(root)+'/',''))
  elif t.is_file():shutil.copyfile(t,dr/'metadata'/t.name)
 for t in sorted(lab.iterdir()):
  if t.suffix in ('.cpp','.inc','.py','.in','.hpp','.h')and t.stem not in ('recheck','packdata','publish','pkgpart','work_idle','makefit'):
   if t.suffix=='.py':ast.parse(t.read_text())
   shutil.copyfile(t,dr/'lab'/t.name)
 put(dr/'README.md',"""# NJ3　N2～N6 联合训练结果与复核

建议先看 NJ3.md、NJ3.xlsx 和 Handoff.md。负 BD-rate 表示同质量节码。时间以参照为 100%。shares.csv 使用去标识后的对数码率，正数为节省。

在此目录运行 `python3 -B recheck.py`。仅需要 Python 标准库和随包的台账模块。程序校验指纹、训练与测试分离、模式映射、受限表数、训练复算记录、原生解码记录、分量曲线、直接增量、同核时间比与访问计数。SHA256SUMS 不含自身。

## 常用数据

- csv/catalog.csv 为 454 个开关。switch.csv 给出 541 个逻辑名称，register.csv 是累计 1,753 个 N 系列编号。工程的 NJ3-modes.csv 在 n 和 weight_B 两列只计 N2～N6，完整口径看 catalog 的 tables 和 weight_B。
- cases.csv 提供 64 个测试点的 Current 指纹。points.csv 是 26,496 个实际整数重放点，计入实验身份。curves.csv、direct.csv、summary.csv 和 comparisons.csv 记录各曲线。extended.csv 中的 LB7 和 RAC 复用已有窗口。不同样本范围请分开读取。
- component.csv 区分子项独立、与老版本的直接对照、末加与去掉。marginal.csv 区分五族末加、原五族与原整模回填。shares.csv 仅作归因。
- diagpoints.csv 为 1,152 个单独诊断点。diagnostics.csv、factor.csv 给出任务系数固定后的对照。one 采用同一地址逐张轮流独占。历史开发候选里的 WPrivate 和 Alone 使用 M 地址，未作为这些同地址对照。
- directions.csv、activity.csv、reach.csv、cells.csv、overlap.csv、examples.csv 分别记录任务间系数、实际查询和逐项示例。timing.csv、elapsed.csv、cpu.csv、rounds.csv 记录同批多轮的解码 CPU 时间。后缀 opt 使用独立等价实现，单独比较。
- 每次记录都保留源程序或码流哈希。native.csv 和 decode.csv 为原生正确性验证。binary.csv、changes.csv 说明存储及代码变化。

## 复现边界

models 保存定点权值、选址种子与训练参数。metadata 包含构造数据和规则。lab 为本地实验流程代码快照，需要原项目先前研究材料及相应目录才能再次运行。常规编解码请使用 NJ3-HHI.zip，单独训练和采集入口见 NJ3-training.zip。原视频、原码流、观测数据、程序和大日志未重复分发。等价实现补丁与主实验工程分开。未运行正式全帧或服务器批量任务。
""")
 paths=[(str(t.relative_to(dr)),t) for t in sorted(dr.rglob('*')) if t.is_file()and t.name!='SHA256SUMS']
 put(dr/'SHA256SUMS',''.join(sha(t)+'  '+n+'\n'for n,t in paths))
 subprocess.run([sys.executable,'-B','recheck.py'],cwd=dr,check=True)
 pack(release/'NJ3-results.zip',paths+[('SHA256SUMS',dr/'SHA256SUMS')])
if __name__=='__main__':collect()
