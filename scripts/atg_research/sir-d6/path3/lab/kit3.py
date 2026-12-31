from proj import *
import zipfile,tempfile,shutil
notes='''# SIR-D6-03　离线研究包

先在解压根目录运行 `sha256sum --quiet -c SHA256SUMS`。内含冻结研究原型、模型、逐点资料及项目的 BD-rate 计量副本，不含源视频、码流、逐事件轨迹或编译产物。主报告、17 页工作簿及冻结清单在 `sir-d6/path3/release`。两份模型为 `sir-d6/path3/work/Profile8.param` 及 `Profile4.param`。

## 可以离线执行的复算

```bash
cd sir-d6
export PYTHONPATH=path3/lab:lab
python3 -B path3/lab/verify3.py
python3 -B -c 'from proj import compile3;compile3("example")'
path3/work/example
```

第一项检查使用 Python 3.10 或更高版本和标准库。它独立检查冻结摘要、计量和身份，重算四点 BD-rate、替换结果、CPU 中位数和按片源汇总。该核验读取已登记的摘要，不会重新解码视频。第二项在使用 GCC 11.4、C++17、OpenMP 和 AVX2 的 x86-64 平台验证短例与权值位宽。以生成副本为工作目录，可用 `python3 -B path3/lab/book3.py`、`python3 -B path3/lab/paper3.py` 重新生成表格和报告。新工作簿压缩时间戳可能不同，勿在原始存档上覆盖。

## 原型与进一步复现

- 冻结候选的前向、反馈、长期校准及算术入口见 `path3/lab/lift.hpp`、`fixed.hpp`、`runtime.hpp`、`decoder3.cpp`。各项输入定义由 `lab/atom.hpp` 与原 567 的工程宿主提供。R38 与 R10 使用临时独立 SPS 标识。原型仅能同时处理一个活跃子流。
- 重新构建 Read03 需要用户原有 `e10-q2/HHI` 中 567 的源码、同版本头文件与 `build/vscode-r` 生成的对象和静态库。在研究包副本中执行 `python3 -B path3/lab/build3.py /实际路径/e10-q2/HHI`，得到 `path3/work/Read03`。启动时相对路径以 `sir-d6` 为当前目录。该命令不启动解码。若追求原二进制摘要，可将 D6_BUILD_PATH 设为原始 sir-d6 目录，用 GCC 的源码路径映射重现断言字符串。
- 完整训练依赖原 BVI-DVC 的有序 `sample.rich`、字段文件以及 `work/train.txt`。样本身份和切分见 `tables/cohort.csv` 及 `path3/tables/source.csv`。训练逻辑在 `jtrain.cpp` 和 `adapt.hpp`，命令为 `path3/work/jtrain 6`。在新副本中用 `python3 -B -c 'from proj import compile3;compile3("jtrain");compile3("lift")'` 构建。拟合与筛选分开，`path3/work/lift select lift` 用已有四源选择记录和本轮参数生成候选。正式报告核验以冻结权值为准。训练、采集与原生重放不属于上述离线复算。
- `replay3.cpp` 使用逐事件状态产生算术载荷，再反向读出核验。`doctc.py`、`timing3.py`、`proof3.py` 分别整理新流、计时、核验原生哈希，依赖此前本地归档、原程序、宿主和许可。`bvicodes.cpp` 与 `charges.py` 在六源历史复核集上执行整数消融。Write8、Cal38 只用于离线计量。生产编码器和并行解码器均未交付。
- 选型前的中间记录按历史顺序保留。`calibrate.json` 曾发现第 33 项映射有误，原文件在 `path3/work/before`。最终使用 `calibrate-r2.json` 与 `pair.json`。原始浮点汇总表中四舍五入前极小的零差可能被统计为胜点，正式结果仅引用含容差的 `holdout.csv` 与按实际流计量的 `bvi_charges.csv`。BVI 正值表示节省，CTC 采用负 BD-rate 表示节省。
'''
def archive():
 out=dist/'SIR-D6-03-materials.zip';files=set()
 for a in (lab,srcdir):
  for f in a.iterdir():
   if f.suffix in ['.cpp','.hpp','.py','.h','.inc','.md']and f.stem not in ['archive','kit','publish','publish2','publish3','kit3']:files.add(f)
 for f in (root/'path2/lab').iterdir():
  if f.suffix in ['.hpp','.h','.inc','.cpp']or f.name in ['pack.py','streams.py','combo.hpp']:files.add(f)
 files.update(tb.glob('*.csv'));files.update(dist.glob('*.json'))
 files.update(wk.glob('*.list'));files.update((wk/'before').glob('*'))
 files.update(wk.glob('J16_*_6.bin'))
 files.update(p0 for p0 in (p/'e10-q2/ledger').glob('*.py'))
 for k in ('pair','calibrate-r2','calibrate'):
  info=json.loads((dist/(k+'.json')).read_text())
  files.update(root/q for q in info.get('files',info.get('hashes',{})))
 files.update([root/'SIR-D6.md',t/'cohort.csv',d5/'meta/E10Probability.h',d5/'tables/targets.csv',root/'path2/tables/ctc.csv',root/'path2/tables/arithmetic.csv',root/'path2/work/C16_3_6.bin',wk/'Stage3VLC.cpp',dist/'SIR-D6-03.md',dist/'SIR-D6-03.xlsx'])
 files.update(root/'path2/work'/k for k in ['TagReader.cpp','StageBin.cpp','StageVLC.cpp'])
 files.update(work/(k+'.txt')for k in ['train','select','check'])
 files.update(r0/'logs'/k for k in ['example','q0','scalar','liftcheck'])
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as h:
  lines=[]
  for f in sorted(files):
   rel=str(f.relative_to(p));assert f.is_file()and not f.is_symlink()
   if f.suffix not in ('.param','.bin','.dat','.xlsx'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY',f.read_bytes()),f
   h.write(f,rel);lines.append(sha(f)+'  '+rel)
  h.writestr('README.md',notes);lines.append(hashlib.sha256(notes.encode()).hexdigest()+'  README.md')
  h.writestr('SHA256SUMS','\n'.join(lines)+'\n')
 print('files',len(files),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=wk)as a:
  f=Path(a)
  with zipfile.ZipFile(out)as h:assert h.testzip()is None;h.extractall(f)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=f,check=True)
  for cmd in [['python3','-B','path3/lab/verify3.py'],['python3','-B','-c','from proj import compile3;compile3("example")'],['path3/work/example']]:
   subprocess.run(cmd,cwd=f/'sir-d6',env=dict(os.environ,PYTHONPATH="path3/lab:lab"),check=True)
  src=f/'sir-d6'
  subprocess.run(['python3','-B','path3/lab/build3.py',p/'e10-q2/HHI'],cwd=src,env=dict(os.environ,PYTHONPATH='path3/lab:lab',D6_BUILD_PATH=str(root)),check=True)
  assert sha(src/'path3/work/Read03')==sha(wk/'Read03')
  print('rebuild identical',sha(wk/'Read03'))
if __name__=='__main__':archive()
