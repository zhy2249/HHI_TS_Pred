from codezip import *
def packdata():
 package=release/'data';package.mkdir(exist_ok=True)
 fns=['SF1.md','SF1-R1.xlsx','Handoff.md']
 for f in fns:shutil.copyfile(release/f,package/f)
 shutil.copyfile(lab/'recheck.py',package/'recheck.py')
 for d0 in ('csv','ledger','lab','metadata'):(package/d0).mkdir(exist_ok=True)
 for f in (root/'ledger').glob('*.py'):shutil.copyfile(f,package/'ledger'/f.name)
 for f in lab.iterdir():
  if f.is_file()and f.suffix in ('.py','.cpp','.h','.inc','.inl')and f.stem not in ('recheck','publish','archive'):shutil.copyfile(f,package/'lab'/f.name)
 for f in tables.glob('*.csv'):shutil.copyfile(f,package/'csv'/f.name)
 for f in meta.iterdir():
  if f.suffix in ('.list','.json','.hash','.h'):shutil.copyfile(f,package/'metadata'/f.name)
 shutil.copyfile(root/'plan.md',package/'plan.md')
 for f in tables.glob('*.json'):shutil.copyfile(f,package/'metadata'/f.name)
 put(package/'README.md','''# SF1　冻结 R1 表交叉

先读 SF1.md。SF1-R1.xlsx 可筛选 214 个模式，csv/catalog.csv 映射模式号和历史编号。csv/rd.csv 给出全部 7,600 个点及 Current 参考，csv/rd_direct.csv 为按参照重算的平均值，rd_curves.csv 为逐片曲线。每片的四点为 22、27、32、37。main、hold、extra 分别为主、补、追加窗。百分数字段 1 表示 1%。

使用 `python3 -B recheck.py` 可独立复算，无需编解码器、训练器或网络。包含项目分量 BD-rate 实现及原始摘要。cpu.csv 保存四个主要计时批次，balance.csv 是 U6 额外复测，precision.csv 分列前四轮、后六轮和合并十轮。factor_ 开头各表用于解释 T9 和 U6 的留存、换入、换出，单独编号 301～306 仅用于离线整数重放，不属于编译开关。原始试验排程与文件哈希见对应 CSV。

lab 为研究代码快照，需依赖本项目原始存档的脚本仅供方法审计。E10ModelWeights.inl 是读取旧记录格式所需的初始模板，实际实验取用的 R1 表由 model_identity.csv 标识，并已嵌入单独交付的工程。无需运行任何训练。仓库外的样本、码流、用户视频、原始权值档和程序二进制未随数据包拷贝。独立工程和 source.zip 的核验值见 csv/packages.csv。
'''.replace('`',chr(96)))
 raw=[(str(f.relative_to(package)),f)for f in sorted(package.rglob('*'))if f.is_file()and f.name!='SHA256SUMS']
 put(package/'SHA256SUMS',''.join(sha(f)+'  '+n+'\n' for n,f in raw))
 subprocess.run([sys.executable,'-B','recheck.py'],cwd=package,check=True)
 zipfiles(release/'SF1-data.zip',raw+[('SHA256SUMS',package/'SHA256SUMS')])
if __name__=='__main__':packdata()
