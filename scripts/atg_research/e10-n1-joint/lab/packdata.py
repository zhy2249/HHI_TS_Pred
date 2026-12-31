from codezip import *
def builddata():
 dst=release/'data';dst.mkdir(exist_ok=True)
 for name in ['NJ1.md','NJ1-R1.xlsx','Handoff.md']:shutil.copyfile(release/name,dst/name)
 for sub in ('lab','metadata','ledger','csv'):(dst/sub).mkdir(exist_ok=True)
 shutil.copyfile(root/'plan.md',dst/'plan.md');shutil.copyfile(lab/'recheck.py',dst/'recheck.py')
 for f in (root/'ledger').glob('*.py'):shutil.copyfile(f,dst/'ledger'/f.name)
 for f in tables.glob('*.csv'):shutil.copyfile(f,dst/'csv'/f.name)
 for f in lab.iterdir():
  if f.is_file() and f.suffix in ('.py','.cpp','.h','.inc') and f.stem not in ['recheck','packdata','publish','viewer','codezip']:shutil.copyfile(f,dst/'lab'/f.name)
 for f in meta.iterdir():
  if f.suffix in ('.json','.inc','.lst','.list','.csv'):shutil.copyfile(f,dst/'metadata'/f.name)
 shutil.copyfile(tables/'guard.json',dst/'metadata/guard.json')
 put(dst/'README.md','''# NJ1 · 独选与合并

优先阅读 NJ1.md 和 NJ1-R1.xlsx。主要方案在 csv/complete.csv，四项对照在 csv/per_task.csv，手动切换按 csv/links.csv 与 csv/catalog.csv。累计编号表为 csv/register.csv。横线或空白表示没有独立测量。R 代表原组三 R1 的 N1，A 与 W 分别为原时域和原非时域 N1。H、B、L 为独选档位。B 这个档位与查表编号前缀 B 的含义不同，不要据此判断其表来源。

使用 `python3 -B recheck.py` 检查全部明细、曲线、增量、模式、物理表数、分摊、解码一致性与计时。只需 Python 标准库。SHA256SUMS 覆盖包内每个文件。原码流、视频、开发轨迹和编译产物未随数据包复制。

csv/points.csv 含实际计费比特和码率、Current 参考、PSNR 及两边文件哈希。单项作用范围用模式表关联。各配置四个 QP，逐分量先按 PCHIP 积分，6∶1∶1 按片加权再对两片等权。direct.csv 每行都是直接参考，win 或 wins 按计费比特严格减小统计。main、hold、extra 分别为主、补、追加窗。cpu.csv 的 round 为 0 时仅用于预热，timing.csv 按点聚合。表中百分数 1 表示 1%。

lab 和 metadata 内为本地实验流程快照，data.py 中的历史目录是对本项目原始存档的引用。它们需要旧工程、码流和权值等输入，顺序为采集核对、二阶筛选、候选评价与共享预算分配、冻结、整数重放、程序验证、计时和汇总。重放代码需要源采集路径，不能仅靠 CSV 重造码流。可直接编译的版本为独立交付的 NJ1-HHI.zip。源码包和完整工程由 csv/packages.csv 标识，交付默认 Pr（17）。
'''.replace('`',chr(96)))
 filelist=[(str(f.relative_to(dst)),f)for f in sorted(dst.rglob('*')) if f.is_file() and f.name!='SHA256SUMS']
 put(dst/'SHA256SUMS',''.join(sha(f)+'  '+k+'\n'for k,f in filelist))
 subprocess.run([sys.executable,'-B','recheck.py'],cwd=dst,check=True)
 zipfiles=filelist+[('SHA256SUMS',dst/'SHA256SUMS')]
 zip0(release/'NJ1-data.zip',zipfiles)
if __name__=='__main__':builddata()
