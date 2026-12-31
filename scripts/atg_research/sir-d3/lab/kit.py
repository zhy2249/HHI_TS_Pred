from base import *
import tempfile,zipfile
def pack():
 dst=release/'SIR-D3-materials.zip'
 with tempfile.TemporaryDirectory(dir=work)as temp:
  d=Path(temp)
  for k in ['meta','models','tables','packed']:shutil.copytree(root/k,d/k)
  (d/'lab').mkdir()
  for f in lab.iterdir():
   if f.suffix in ['.py','.hpp','.cpp','.md'] and f.stem not in ['publish','kit','recheck']:shutil.copyfile(f,d/'lab'/f.name)
  for f in ['design.md','freeze.json','formula.json','supplement.json']:shutil.copyfile(root/f,d/f)
  for f in ['SIR-D3.md','SIR-D3.xlsx']:shutil.copyfile(release/f,d/f)
  shutil.copyfile(q/'HHI/COPYING',d/'COPYING')
  shutil.copyfile(lab/'recheck.py',d/'recheck.py')
  write(d/'README.md','''# SIR-D3　复核说明

先读 SIR-D3.md、SIR-D3.xlsx。结果均为常规事件记录的数学分析。文件不能载入正式编解码器。沿用项目许可，见 COPYING。

## 在任意目录核验

解压后在包根目录运行 `python3 -B recheck.py`，使用 Python 3.10 以上及 NumPy。本轮使用 Python 3 和 NumPy 2.2.6。复核使用临时副本。校验输入指纹，重算 23 份表、127 个数值布局、频谱秩与真实支撑，检查两种实现的 2,048 组费用、报告、工作簿页数和数值。没有视频或码流处理。这里从已汇总的每点和子语法费用重算，不把复核视为对大体积原始数据的再次独立验证。

- `tables/scorecard.csv` 是主结果。N07 与 N02 各自按 Current 的整点比特归一。pair 为两项合计。old 为 567 在该范围的节省，saving 为候选，change 为差值百分点，ret 为范围内的收益保留率。total 是将其他部分按 567 保持不变时的整版预测值。仅在各自样本范围内比较。
- `tables/valid.csv`、`adjusted.csv`、`router.csv`、`follow.csv`、`lift.csv` 为常规事件名义码量的各组输入。cid 从零开始对应 `cases.csv`。base 为 Current 的常规事件费用，old 为 567，cost 为候选。LB 对应 cfg 0、RA 对应 1。`observed.csv` 的 source 0、1、2、3 依次为 BVI 拟合、开发、旧 CTC LB、旧 CTC RA。
- `tables/points.csv` 中 N07 和 pair 只有 36 点，其中 4 点的相同时间窗未齐四点。N02 有 64 点。`gains.csv` 的 both 是两套各 8 点的合并。扩展 LB7、RAC 分别为 LB 七片、RA 四片 C。`by_qp.csv`、`by_title.csv`、`sensitivity.csv` 不进行跨样本范围混算。
- `tables/whole.csv` 计入另外 234 项和共用概率比值。`sizes.csv` 只计本轮两项或拆开的单项。`cost.csv` 的分母为命中相应语法组的事件数。`previous.csv` 列出 D2 的标量逻辑参照。
- `meta/` 包含输入定义和投影构造参数，`models/` 包含投影结果、数值读出与校准参数，`packed/` 是同一给定字段接口下的紧凑数值表示。`.s3` 按组包含段长、组号、校准标志及参数。解析特例另在末尾附有四字节规则标记。所有有效位数、字段接口、原子判断与公式见 `lab/shape.py`、`lab/encode_model.py`、`lab/formula.py`。上游特征生成和原状态保持不变。

## 复用原始档案重算

另解压一份到空目录。要求小端 Linux、GNU C++17、NumPy 和约 2.5 GiB 空余空间。将环境变量 P 指向原始档案的共同上级目录，包含 sir-d2、sir-d1、e10-ma1、e10-nj2、e10-nj3、e10-q2、e10-n1-joint、e10-r0123 等既有目录，历史归档挂载保持可用。

执行 `python3 -B lab/redo.py --archived`。入口只编译数值计算程序。从既有事件及地址记录恢复矩阵，核验与历史指纹一致，重新拟合和评分。若已在该解压副本 work 下放置与 `tables/aligned.csv` 匹配的 38 个事件矩阵，可用 `--aligned`。权值的逐字节复算受平台、浮点数学库和编译器影响。本轮在独立工作目录通过 --aligned 重新拟合并复核了冻结模型和结果。该入口仅在原始档案环境复用，无需启动任何视频应用。

拟合、开发与验证清单分别为 `bvi.csv`、`cases.csv`、`availability.csv`、`train_index.csv`。`freeze.json` 为 63+9 个预先确定的读法，`supplement.json` 和 `formula.json` 为看到现象后做的探索性对照。包中不含原始视频、测试码流、大型轨迹或待执行的编码任务。''')
  files=sorted(f for f in d.rglob('*')if f.is_file())
  for f in files:
   if f.suffix!='.s3':assert not re.search(rb'/(?:home/zhy|mnt/[a-z])/|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY',f.read_bytes()),f
  write(d/'SHA256SUMS',''.join(f"{sha(f)}  {f.relative_to(d)}\n"for f in files))
  with zipfile.ZipFile(dst,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
   for f in files+[d/'SHA256SUMS']:z.write(f,f.relative_to(d))
 with tempfile.TemporaryDirectory(dir=work)as tmp:
  with zipfile.ZipFile(dst)as z:assert not z.testzip();z.extractall(tmp)
  subprocess.run([sys.executable,'-B','recheck.py'],cwd=tmp,check=True)
 write(release/'SHA256SUMS',''.join(sha(f)+'  '+f.name+'\n'for f in sorted(release.iterdir())if f.is_file()and f.name!='SHA256SUMS'))
 print(len(files),dst.stat().st_size)
if __name__=='__main__':pack()
