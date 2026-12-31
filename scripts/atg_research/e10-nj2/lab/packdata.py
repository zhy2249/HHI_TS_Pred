from packages import *
def collect():
 dr=release/'analysis'
 for t in ('metadata','csv','models','ledger','lab'):(dr/t).mkdir(exist_ok=True,parents=True)
 for file in ('NJ2.md','NJ2.xlsx','Handoff.md'):shutil.copyfile(release/file,dr/file)
 shutil.copyfile(root/'plan.md',dr/'plan.md');shutil.copyfile(lab/'recheck.py',dr/'recheck.py')
 for t in tables.glob('*.csv'):shutil.copyfile(t,dr/'csv'/t.name)
 for t in (root/'ledger').glob('*.py'):shutil.copyfile(t,dr/'ledger'/t.name)
 for t in meta.iterdir():
  if t.is_file()and t.suffix in ('.list','.json','.inc','.h'):shutil.copyfile(t,dr/'metadata'/t.name)
 for t in models.iterdir():
  if t.is_file():shutil.copyfile(t,dr/'models'/t.name)
 for t in lab.iterdir():
  if t.is_file()and t.suffix in ('.py','.cpp','.inc','.hpp','.h','.in')and t.stem not in ('recheck','publish','packdata'):shutil.copyfile(t,dr/'lab'/t.name)
 put(dr/'README.md','''# NJ2　N1 多任务联合训练研究数据

先读 NJ2.md 和 NJ2.xlsx。csv/catalog.csv 记录 350 个实际开关与别名所在的模式，csv/links.csv 是所有逻辑开关，csv/key.csv 汇总首项、后三项、单开、完整 N1、六项和整模。相同程序模式只测一次。负 BD-rate 节码，时间以参考为 100%。空白为未单独测量。

解压后在本目录运行 `python3 -B recheck.py` 可复核清单、训练权值文件、各窗口逐点数据、分量和直接对照曲线、匹配因子对照及解码计时，只需 Python 标准库和内附 ledger。SHA256SUMS 覆盖包内每个文件。

points.csv 为三个窗口共 16,800 点。later_points.csv 为另外 4 个窗口。later_summary.csv 的 LB7 与 RAC 对多套数据按不重复片源作汇总，不能当作新增独立验证。factor_points.csv 是额外固定门控的机制研究，只用于整数重放，不是正式可编译模式。cpu.csv 中轮数 0 为预热。主比较六轮，其他批次两轮。reference C 的原表读取量用已核对的原始 30 / 26 路径计入。

models 为本轮定点模型和选址初始化，metadata 为映射、锁定方案及指纹。lab 为本轮代码快照，依赖原项目历史材料，需那些材料才能重放原码流。完整编解码工程见 NJ2-HHI.zip，source.zip 仅为源码。与历史数据目录无关的独立训练重建入口在 NJ2-training.zip 中，支持 M30 及 M34。输入片、轨迹和码流未重复打包。'''.replace('`',chr(96))+'\n')
 paths=[(str(t.relative_to(dr)),t)for t in sorted(dr.rglob('*'))if t.is_file()and t.name!='SHA256SUMS']
 put(dr/'SHA256SUMS',''.join(sha(t)+'  '+n+'\n'for n,t in paths))
 subprocess.run([sys.executable,'-B','recheck.py'],cwd=dr,check=True)
 pack(release/'NJ2-results.zip',paths+[('SHA256SUMS',dr/'SHA256SUMS')])
if __name__=='__main__':collect()
