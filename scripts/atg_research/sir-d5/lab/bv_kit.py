from base import *
import tempfile,zipfile
dest=release/'SIR-D5-materials.zip'
with tempfile.TemporaryDirectory(dir=work)as tmp:
 base=Path(tmp)
 def add(f,rel=None):
  path=base/(rel or f.relative_to(root));path.parent.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(f,path);assert sha(f)==sha(path)
 for f in [root/'bvi_protocol.md',release/'SIR-D5.md',release/'SIR-D5.xlsx']:add(f)
 for f in sorted(models.glob('BV_*.net')):add(f)
 for f in sorted(t.glob('bv_*.csv')):add(f)
 for n in ['bvi','panel','quality','targets','sources','bvi_plan']:add(t/(n+'.csv'))
 for f in sorted(meta.iterdir()):
  if f.suffix in ('.h','.txt','.list','.json') or '_final_' in f.name:add(f)
 for f in ['base.py','batch.py','observer.py','convert.cpp','samples.hpp','rich_signals.hpp','bypass.hpp','sequence.hpp','SIR_D4.hpp','bv_engine.hpp','bv_pair.cpp','bv_choose.py','bv_dev.sh','bv_score.cpp','bv_serial.cpp','bv_guard.cpp','bv_recheck.py','bv_probe.cpp','bv_probe.py','bv_book.py','bv_cells.py','bv_final.sh','bv_index.py','bv_rollup.py','bv_epochs.py','runbv.sh']:add(lab/f)
 for f in ['snapshot.h','trace.h']:add(p/'e10-st2/lab'/f,'inputs/'+f)
 # The packaged reader can use the local snapshot definitions, with the same frozen HHI archive.
 s=(base/'lab/observer.py').read_text().replace("p/'e10-st2/lab'/f","root/'inputs'/f")
 write(base/'lab/observer.py',s)
 s=(base/'lab/batch.py').read_text().replace("str(f).startswith('/mnt/e/HHI_Training/BVI-DVC/Bitstreams/')","'BVI-DVC' in f.parts and 'Bitstreams' in f.parts")
 write(base/'lab/batch.py',s)
 write(base/'README.md',r'''# SIR-D5 离线复核材料

`release/SIR-D5.md` 是结果与数学说明。主模型为 `models/BV_A4.net`，直接分支为 `models/BV_D4.net`。各文件按小端 FP32 依次保存 28,648×48 个嵌入和 48×48 个递归矩阵元素。文件只适用于本数值原型。材料不含旧探索网络、完整 HHI、视频、码流、逐事件轨迹或主机配置。

## 只核对结果

在解压根目录执行 `sha256sum -c SHA256SUMS` 和 `python3 -B lab/bv_recheck.py`。仅需要 Python 3 标准库。脚本检查冻结清单、各模型哈希、训练片源隔离与计数，从已汇总到任务的费用独立计算 64 点和主范围。它不能代替重新解码或重训。

在独立解压副本用 `python3 -B lab/bv_rollup.py`、`python3 -B lab/bv_epochs.py`、`python3 -B lab/bv_probe.py`、`python3 -B lab/bv_book.py` 重建派生表和工作簿。浮点环境及 ZIP 时间戳会影响二进制哈希。完整原始费用表是 `bv_test.csv`。c0、c1、c2、c3、c4 分别对应 A、A75D25、各半、A25D75、D。金额单位为 bit。`bv_full.csv` 依相同格式记录完整 BVI 开发组。

## 有本机数值轨迹归档时

另取一个解压副本。GNU C++17、OpenMP、小端 x86-64。以下命令从解压根目录执行。

```bash
mkdir -p obsbuild
g++ -std=c++17 -O3 -ffast-math -march=native -DWIDTH=48 -fopenmp lab/bv_pair.cpp -o obsbuild/train
g++ -std=c++17 -O3 -ffast-math -march=native -DWIDTH=48 -fopenmp lab/bv_score.cpp -o obsbuild/score
g++ -std=c++17 -O3 -ffast-math -march=native -DWIDTH=48 -fopenmp lab/bv_guard.cpp -o obsbuild/guard
```

1. 仅推理需要把 `tables/sources.csv` 中对应哈希的 .rich 和 .extra 放入 work/。执行 `bash lab/bv_final.sh`。没有这些轨迹时使用小型复核脚本，勿以其他数据替代。历史 .rich 的旧探索槽仅用于干扰测试，预测器不读取它。
2. 复训需要把 BVI 下的 137 对 sample.rich 与 sample.extra 按 `meta/bv_fit.list` 和 `meta/bv_dev.list` 放入 bvi/编号/。按 `tables/bvi.csv` 的 rich、extra 列核对存档哈希。仅使用新副本，清空副本中的旧开发费用表 bv_pre1 至 bv_pre4 后运行 `obsbuild/train 0 4` 和 `bash lab/bv_dev.sh`。前两轮预选原来采用串行实现，分流并行版以码流为单位并行。同片内不打乱时间顺序。冻结前不得运行外部评价并回选参数。
3. 若只有原始 BVI 存档，需另有宏 567 所属的 e10-q2/HHI 工程与已构建的 vscode-r 对象，以及 e10-r0123/metadata/bvi.json 和 sir-d3/tables/bvi.csv。环境变量 P 指向这些旧目录的公共上级。保留本机原始 manifest 的文件映射。在新副本执行 `python3 -B lab/observer.py` 和 `g++ -std=c++17 -O3 lab/convert.cpp -o obsbuild/convert`。仅在有相应范围授权时对 BVI 旧流执行 `python3 -B lab/batch.py 137` 和 `python3 -B lab/bv_index.py`。观察器拒绝非 Current 标识。回读完成会产生约 11 GiB 的本地数值文件。
4. 若更改编译器或目标架构，浮点阈值边界可出现变化。受控整数移植和实际 BD-rate 仍未完成。本包没有正式测试或服务器入口。
'''.replace('`',chr(96)))
 files=[f for f in sorted(base.rglob('*'))if f.is_file()]
 for f in files:
  if f.suffix!='.net' and f.suffix!='.xlsx':
   assert not re.search(rb'/(?:home/zhy|mnt/[a-z])/|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY',f.read_bytes()),f
 write(base/'SHA256SUMS',''.join(sha(f)+'  '+str(f.relative_to(base))+'\n'for f in files))
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z0:
  for f in files+[base/'SHA256SUMS']:z0.write(f,f.relative_to(base))
with tempfile.TemporaryDirectory(dir=work) as tmp:
 with zipfile.ZipFile(dest)as z0:assert z0.testzip()is None;z0.extractall(tmp)
 subprocess.run(['sha256sum','-c','SHA256SUMS','--quiet'],cwd=tmp,check=True)
 subprocess.run([sys.executable,'-B','lab/bv_recheck.py'],cwd=tmp,check=True)
 for n in ['bv_pair','bv_score','bv_guard','convert']:subprocess.run(['g++','-std=c++17','-fopenmp','-DWIDTH=48','-fsyntax-only','lab/'+n+'.cpp'],cwd=tmp,check=True)
write(release/'SHA256SUMS',''.join(sha(f)+'  '+f.name+'\n'for f in sorted(release.iterdir())if f.name!='SHA256SUMS'))
for f in release.iterdir():
 with f.open('rb')as fi:os.fsync(fi.fileno())
print('verified',len(files),dest.stat().st_size,sha(dest))
