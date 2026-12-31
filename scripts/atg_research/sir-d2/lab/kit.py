from base import *
import tempfile,zipfile
def pack():
 dst=release/'SIR-D2-materials.zip'
 with tempfile.TemporaryDirectory(dir=work)as tmp:
  d=Path(tmp);(d/'tables').mkdir();(d/'lab').mkdir();(d/'models').mkdir()
  for base0 in ['freeze.json','follow.json','match.json','design.md']:shutil.copyfile(root/base0,d/base0)
  for b in ['SIR-D2.md','SIR-D2.xlsx']:shutil.copyfile(release/b,d/b)
  for f in lab.iterdir():
   if f.suffix in ['.md','.py','.cpp','.hpp','.sh']and f.stem not in ['recheck','kit','publish','trim','bookhead','booktail']:shutil.copyfile(f,d/'lab'/f.name)
  shutil.copyfile(q/'HHI/COPYING',d/'COPYING');shutil.copyfile(lab/'recheck.py',d/'recheck.py')
  for sub in ['meta','packed']:shutil.copytree(root/sub,d/sub)
  for f in models.iterdir():
   if f.suffix in ['.atlas','.eval','.indexed','.coeff','.txt'] and not f.name.startswith('x'):shutil.copyfile(f,d/'models'/f.name)
  for f in t.glob('*.csv'):
   if f.name.endswith(('_record.csv','_layout.csv','_profile.csv'))or re.match(r'^dev[0-9](_families)?\.csv$',f.name):continue
   shutil.copyfile(f,d/'tables'/f.name)
  for q0 in ['freeze','follow','match']:
   for f,hh in pointer(d/(q0+'.json'))['files'].items():assert sha(d/f)==hh
  write(d/'README.md','''# SIR-D2　已有常规事件的离线重构

先读 SIR-D2.md 和 SIR-D2.xlsx。报告给出推导、试验边界、候选取舍及可复算实例。每项均为名义费用，包内文件只供分析，不可作为视频码流或正式模型载入编解码器。沿用工程许可，见 COPYING。

## 只用本包复核

解压，在解压根目录运行 `python3 -B recheck.py`。使用 Python 3.10 以上标准库，无需编译。复核过程通过临时副本验证 SHA-256 和三个冻结清单，重新计算 23 张结果表，逐项打包并验证 42 个模型、55 个候选的指标、15 个事件与方案组合、报告正文、工作簿数值和每页行数。不会运行任何视频程序。原始曲线和序列归属见 tables/cases.csv。

- `tables/valid0,valid2,valid8,valid9.csv` 为按语法组和工作点分解的名义费用，按 case_id 从 cases.csv 的零基序号查找。各行只有统计值。base 是原重训练 Current，old 为 567，new 为新模型。reads 记录原启用量，不能用作新模型运行时成本。新成本按 gate_ops、counts、traffic 计算。
- `tables/scorecard.csv` 汇总全替换主窗、追加窗和扩展部分替换。`main.csv` 合并资源与成本。`estimates.csv` 中 full 完整替换共 36 点，四个零散点只在此表。common 仅替换 232 项，未替换项照计 567。`branches.csv` 的分母是整点比特，`usage_task.csv` 的运算分母为全部常规事件。
- `tables/atoms.csv` 是原条件编号。`models/` 包括旧坐标组合及统一响应的数值原型。`.atlas` 是共享向量、数值格或奇偶展开，`.indexed` 为数学核对时的展开形式。`.eval` 是重建新地址的对照。`packed/` 中每项为同一布尔字段接口下的紧凑参数，见 lab/image.py。它假设双方已有字段表达式、门控计算规则和历史机制。尚未验证跨平台编解码。
- `tables/reference_traffic.csv` 和 `collisions.csv` 是聚合后的字典编号访问统计。`fixture.csv` 仅保留可复核的三个工作事件。`example.csv` 给出原预测和四种读法。总体权值和开发选择见 `meta/`、`tables/development.csv`、`dev8_summary.csv`、`dev9_summary.csv`。非入选的试算材料仅用于追溯，不能与冻结结果混用。

## 以原有归档重算

以下入口仅供同一归档环境核对，另解压一份使用。小端 Linux、g++ 支持 C++17、Python 与 NumPy，空闲约 2.5 GiB。环境变量 P 指向含有 sir-d1、e10-ma1、e10-nj2、e10-nj3、e10-q2、e10-n1-joint、e10-r0123 等原归档的父目录。使用 `python3 -B lab/redo.py --archived`，复用该环境已有的真实事件、追踪记录和归档参数。原始记录位置按 inputs.py、inputs.csv 与 aligned.csv 校验，不随包重复分发。只编译数值程序，生成新的临时统计数组，不编译和调用编解码器。电脑内存紧张时请勿并行启动多份。

inputs、layout、teacher、matrix、protocol 从历史归档重组矩阵。project 与 select0 对 22,656 个观察子集进行费用分解，choose、hybrid、fewer、linear、characters 完成候选拟合。redo 采用已锁定的早期 t 系列及自由选址对照和初始字典，重新拟合本轮主要 H/R、X/Y、仿射和等预算候选，再重算各组验证数据。lab/ 下还保留原有的 fit、stage、pilot_fold、tune、share、start 等早期对照构造程序，低层算法和采样参数详见报告。编译器、浮点求和或数学库改变可能影响重训练权值，脚本遇到指纹差异会退出。主文档数值复核以附带的冻结参数为准。
''')
  files=sorted(q0 for q0 in d.rglob('*')if q0.is_file())
  for f in files:
   if f.suffix in ['.txt','.cpp','.hpp','.py','.md','.csv','.h','.inc','.inl','.sh']:
    assert not re.search(rb'/(?:home/zhy|mnt/[a-z])/|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY',f.read_bytes()),f
  write(d/'SHA256SUMS',''.join(f"{sha(f)}  {f.relative_to(d)}\n" for f in files))
  with zipfile.ZipFile(dst,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as out:
   for f in files+[d/'SHA256SUMS']:out.write(f,f.relative_to(d))
 with tempfile.TemporaryDirectory(dir=work)as tmp:
  with zipfile.ZipFile(dst)as z:assert not z.testzip();z.extractall(tmp)
  subprocess.run([sys.executable,'-B','recheck.py'],cwd=tmp,check=True)
 write(release/'SHA256SUMS',''.join(sha(f)+'  '+f.name+'\n'for f in sorted(release.iterdir())if f.is_file()and f.name!='SHA256SUMS'))
 print(len(files),dst.stat().st_size)
if __name__=='__main__':pack()
