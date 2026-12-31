from base import *
import tempfile,zipfile
def pack():
 out=release/'SIR-D1-materials.zip'
 with tempfile.TemporaryDirectory(dir=work) as dr:
  folder=Path(dr)
  for f in ['SIR-D1.md','SIR-D1.xlsx']:shutil.copyfile(release/f,folder/f)
  shutil.copyfile(root/'design.md',folder/'design.md')
  shutil.copyfile(q/'HHI/COPYING',folder/'COPYING')
  shutil.copytree(meta,folder/'meta');shutil.copytree(t,folder/'tables')
  (folder/'lab').mkdir()
  for f in lab.iterdir():
   if f.name in ('kit.py','publish.py')or not f.is_file():continue
   shutil.copyfile(f,folder/f.name if f.name=='recheck.py'else folder/'lab'/f.name)
  write(folder/'README.md','''# SIR-D1 数学分析材料

完整说明在 SIR-D1.md，SIR-D1.xlsx 含 16 个工作表。节省为正。首选读 01、06、08、10、13、15 和 16。D4-P 在数据表中称 pairFilter，D4-Y 称 pairAll。所有结论均限数学接口和已有事件上的离线价格。

## 独立复核

解压后在根目录运行 `python3 -B recheck.py`，需要 Python 3.10 以上和 NumPy。不要开启 -O。程序先检查 SHA-256，再在临时目录中复算状态分类、条件细分、生存区间、整数流及小例穷举，遍历打包查询，并从逐点数据重新计算汇总。它不依赖项目路径、原视频或编解码器，也不改变原文件。散列清单本身不计入散列。

## 查表与文件

- tables/main.csv 对应 14 种统计口径。individual、perqp、perseq 对应逐点、逐 QP 与逐片。cases 与 inputs 记录旧输入标识和位置。overlap 与 separation 标注原 E4.1 样本重叠。S 为 508，V 为 567。gain 及 extra 等列已经换算成相对于 Current 参考比特的百分数。对照增量的分子分别取两版原始和候选的费用之差。
- 逐读者价格来自 parts.csv 的原始比特和 values.csv 的百分数。Active 排除未覆盖的 N09.5。N09 包含 N09.5。gradients 相关表名为 gradient、decouple。ignore_y 把真假项平均并忽略重置标签的贡献，delay1 只对首龄非空标签取均值。所有输出仅为名义概率费用。
- quotients、conditional、predicates 与 ages、lifetimes、state_layout、trade 记录表示预算和逐级遗忘。ages 的 free 和 end 是免付费期限与最后保留年龄，0 表示不保留。源表内部的 j 从 0 开始。
- points 与 costs 为两次概率映射机制对照。fused_points 与 unified 为一次映射及不确定性包络。availability、scales 给出计分前一刻度可用性。prices、fusions、joint、posterior、adapt、rom 中的原始费用为 bit。导出表中 pct、gain、lo、hi 依各分析脚本按百分数汇总。adapt 的 active、updated、queried 分别记录旧方向非零、所选增量非零及选到非零强度的次数，查询旧方向本身仍有成本。
- D0、D1、D2、D4 等选择见 designs、members，replacement 系列为这些方案的单级读出。joint 的 reader 0 至 5 分别是滤波与控制、联合色度、显著性、末位置、预测模式、LFNST。without_parent 仅是把同一整数增量直接作用在 Current 的诊断。pack 布局在 packing 和 pair_hardware。三种主要布局二次读取的核验结果见 rom 和 packed_check。pair_summary 区分实际真值敏感性。
- evidence 对应后验实值混合的名义费用，states 对应两统计量。bvi 表的 reader 2 为原 Q06，3 为原 Q14。BVI 只有前两级投影，联合列也仅限这两族。dev 权值固定，bvi_check 在以前的工作中作为开发集使用。
- meta 内的稀疏字典、原权值、类号和程序声明供离线数学复核。pkg 为分析用定点字节布局，没有新增视频编码器开关。

## 在原始轨迹环境复算

另解压一份副本，保留原包用于对照。将环境变量 P 指向包含 e10-q2、e10-nj3、e10-r1-split、e10-st2 等原实验数据的上级路径，E 指向有 AtgE4Table.inc 的 E4 工作树。保持原归档挂载。运行 `python3 -B lab/build_data.py`，需要 GNU C++17、小端 Linux。该入口顺序读取本地保存的事件数组、预先计算的查表地址、原打分及系数，仅编译和运行统计程序，绝不调用视频编解码器。大体积原始记录按 inputs、bvi_sources、availability 中的指纹定位，未复制进包。重建中间索引会写到解压副本，原工程和旧数据只读。''')
  items=sorted(f for f in folder.rglob('*')if f.is_file())
  for f in items:
   if f.suffix in ['.txt','.cpp','.hpp','.py','.md','.csv','.h','.inc','.inl']:
    assert not re.search(rb'/(?:home/zhy|mnt/[a-z])/|BEGIN (?:RSA |EC )?PRIVATE KEY',f.read_bytes()),f
  write(folder/'SHA256SUMS',''.join(f"{sha(f)}  {f.relative_to(folder)}\n"for f in items))
  with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
   for f in items+[folder/'SHA256SUMS']:z.write(f,str(f.relative_to(folder)))
 with tempfile.TemporaryDirectory(dir=work)as tmp:
  with zipfile.ZipFile(out)as z:assert not z.testzip();z.extractall(tmp)
  subprocess.run([sys.executable,'-B','recheck.py'],cwd=tmp,check=True)
 write(release/'SHA256SUMS',''.join(sha(f)+'  '+f.name+'\n'for f in sorted(release.iterdir())if f.is_file()and f.name!='SHA256SUMS'))
 print(out.stat().st_size)
if __name__=='__main__':pack()
