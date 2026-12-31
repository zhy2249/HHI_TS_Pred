from base import *
import zipfile,tempfile
def zip_set(f,dest,files):
 with zipfile.ZipFile(f,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for path in sorted(files):z.write(path,path.relative_to(dest))
def build():
 dst=release/'SIR-D4-materials.zip'
 zip_set(release/'storage-D1-D3.zip',root/'reserve',(root/'reserve').glob('*'))
 with tempfile.TemporaryDirectory(dir=work)as tmp:
  d=Path(tmp)
  (d/'lab').mkdir();(d/'tables').mkdir();(d/'meta').mkdir()
  for name in ['models','pkg','reserve']:shutil.copytree(root/name,d/name)
  for f in lab.iterdir():
   if f.suffix in ['.cpp','.hpp','.py','.inc','.md']and f.stem not in ['kit','publish','recheck']:shutil.copyfile(f,d/'lab'/f.name)
  for f in meta.iterdir():
   if not f.name.endswith('.binary'):shutil.copyfile(f,d/'meta'/f.name)
  for f in t.glob('*.csv'):
   if f.stem not in ['pilot','broad','online','start_trust','sample','dynamics','expanded','xtest']:shutil.copyfile(f,d/'tables'/f.name)
  for name in ['design.md','preaudit.json']:shutil.copyfile(root/name,d/name)
  for name in ['SIR-D4.xlsx','SIR-D4.md','SIR-D4.html']:shutil.copyfile(release/name,d/name)
  shutil.copyfile(lab/'recheck.py',d/'recheck.py');shutil.copyfile(q/'HHI/COPYING',d/'COPYING')
  write(d/'README.md','''# SIR-D4　567 的跨任务概率预测

请先阅读 SIR-D4.md 或在浏览器直接打开 SIR-D4.html。SIR-D4.xlsx 含 15 页表格。只针对已有事件做数值研究，未生成视频码流。本包的 C++ 是独立的概率读出与状态提交原型，未接入正式编解码程序，不能用于解码 567 码流。参考软件部分沿用 COPYING。

## 只用包内材料

在解压根目录运行 `python3 -B recheck.py`。Python 3.10 以上标准库即可。程序先校验所有文件与冻结单，再使用临时目录重建参数文件、贡献与对照表、数值核对、工作簿和报告。无需视频、解码器或原记录。该级复核从附带的工作点和任务费用出发。不能替代对大体积历史事件的独立复核。

- `pkg/B8_9.sd4` 为主参数。H16、D8、L4、S4 使用同一接口。P4_9.p4 是极简版本。下划线 9 表示使用四个开发片名得到的一套固定模型。0 至 3 只用于开发轮换。
- `lab/SIR_D4.hpp` 定义 Input、Model、DecoderState、predict、commit 和 reset。调用时仅给出原有整数行、任务身份和公开字段。commit 取得真值后再调用，每事件一次。`lab/Compact.hpp` 是独立 P4 实现。`lab/recompute.cpp` 与 `lab/compact_check.cpp` 示范如何读入并交叉核对。不得把当前真值传给预测函数。
- `tables/panel.csv` 为工作点输入，`tables/reference.csv` 是原版 567 的既有计费身份。`audit.csv`、`develop.csv` 为 31 种读出的按任务费用，cid 对应 panel。`overall.csv` 的 gain 为相对 567 新增名义节省，用 Current 比特归一，host_share 改用 567 比特。total 合计按 Current 比特归一。*_summary.csv 保留开发筛选轨迹的聚合值。
- `contrast.csv` 记录同读取数独立对照。`direction.csv` 记录按指定来源移除后的边际损失，不能直接相加。`images.csv`、`resources.csv` 和 `ram.csv` 分列参数、状态和逻辑工作量。`reserve/` 为旧存储材料，index.csv 中的三个历史大复核包未重复装入。
- 数值文件沿用内部键名。LiteOnly 对应 P4，OneScale 对应 D8，Sparse 对应 S4。NoLag1 为动态误差延迟至四个事件后，静态仍读取短历史。开发过程中未入选的探索性大表只保留汇总，不用于主结论复核。

## 有原始归档时

单独解压一份，在小端 Linux 使用带 C++17 的 GNU 工具链、Python 及 NumPy。环境变量 P 指向含 sir-d1、sir-d3、e10-st2、e10-n1v5、e10-r1-split、e10-r1-splitflag、e10-n1-joint、e10-nj3、e10-q2 的归档父目录，保持原外部挂载。原始输入由 prepare.py 和 inputs.csv 校验。本轮未打包视频、码流、完整轨迹或工作矩阵。

`python3 -B lab/redo.py --score` 重建事件后用冻结系数重新计费，预留至少 2 GiB 临时空间。`python3 -B lab/redo.py --fit-and-score` 还重算训练矩和最终拟合，预留至少 6 GiB。两种入口均只分析已有事件和概率数据，不调用编码器、解码器或服务器。原始拟合使用开发期的整数输出、浮点矩和按片源筛选，编译器与数值库版本可能影响重新拟合的逐字节校验。指纹不同请保持原包复核副本。研究执行时已分别运行各阶段；打包后的独立验证使用上面的 recheck.py。
''')
  files=sorted(f for f in d.rglob('*')if f.is_file())
  for f in files:
   if f.suffix in ['.cpp','.py','.hpp','.md','.h','.txt','.csv','.json','.html']:assert not re.search(rb'/(?:home/zhy|mnt/[a-z])/|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY',f.read_bytes()),f
  write(d/'SHA256SUMS',''.join(sha(f)+'  '+str(f.relative_to(d))+'\n'for f in files))
  zip_set(dst,d,files+[d/'SHA256SUMS'])
 with tempfile.TemporaryDirectory(dir=work)as tmp:
  with zipfile.ZipFile(dst)as z:assert z.testzip()is None;z.extractall(tmp)
  subprocess.run([sys.executable,'-B','recheck.py'],cwd=tmp,check=True)
 write(release/'SHA256SUMS',''.join(sha(f)+'  '+f.name+'\n'for f in sorted(release.iterdir())if f.is_file()and f.name!='SHA256SUMS'))
 os.sync()
 print('delivered',dst.stat().st_size)
if __name__=='__main__':build()
