from eleven import *
import tempfile,zipfile
note=r'''# Pulse8 与 Pulse4

`sir-d6/path11/release` 是阶段报告、工作簿、冻结清单和程序身份。独立实验实现位于 `path11/lab`，使用旧目录里的基础模块。没有原始视频、码流、重建文件或大型训练轨迹。请保留解压目录层次。

## 无视频复算

在解压根目录运行。依赖 Python 3.10、NumPy。对每个片源严格分开拟合、开发和复核，包入的矩阵仅为 19 个训练源的汇总。恢复命令从两个矩阵重新优化 16 个方向并核对小表，随后重算账本。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export OPENBLAS_NUM_THREADS=1
python3 -B path11/lab/restore11.py
python3 -B path11/lab/verify11.py
```

冻结的 Pulse4 使用 `path10/work/V2.dat` 与 `path11/work/B10_8.dat`，Pulse8 使用 `path10/work/V8.dat` 和 `path11/work/S00_8.dat`。两版共同使用原 567、Edge4 和 Proj4 已有数据。新增校准表均为八位尾数。`reconcile11.py` 的非冻结诊断只在 BVI 上估计训练与解码第八项不一致的影响，没有改变测过的原型。它不会由恢复脚本自动运行。

## 研究程序

从 `sir-d6` 执行，编译器支持 C++17 和 AVX2。仅最后一行需要历史 NJ3-Q2 的 567 宿主、构建目录与静态库。把示例末尾的宿主路径换为实际位置。

```bash
python3 -B -c 'from eleven import build11; [build11(k,["-w"]) for k in ("replay11","match11","range11","cross11","low11")]'
path11/work/range11
python3 -B path11/lab/make11.py /实际位置/e10-q2/HHI
```

Read11 在 `sir-d6` 读取模型。设 `D6_BUILD_PATH` 可映射源路径用于断言字符串的可重复构建。码流身份为 0xD65B、0xD68B。回退使用原程序配原流。

- `trace11.cpp` 对既有 Scale8 轨迹作计价。`probe11.cpp`、`teacher11.hpp` 用于前期控制。`mom11.hpp`、`orth11.py` 给出分段检验。`kernel11.cpp` 与 `group11.cpp` 是逐事件相关性与替换试验。
- 具备原有完整拟合轨迹时用 `cross11 train 0` 与 `low11 train 1` 构造两组统计，在 `aggregate11.py` 的 earlier 函数中汇总。`select11.py` 和 `low11.py` 选择方向，`pack11.py` 给出载荷生成规则。`restore11.py` 已包含只从训练矩阵恢复冻结权值所需的过程。所有补充诊断均需与冻结实验区分。
- `replay11.cpp` 实现固定路径算术写出和独立回读，`decoder11.cpp` 将独立概率模型接入原生解析路径。完整码流、每事件状态、原生哈希和计时复查依赖历史工作区及已授权的旧流。独立解压复核只复算已有结果并重建程序，没有在复现包运行新编码、正式全帧或服务器测试。
'''
def build():
 files=set()
 for d in [lab]+[root/('path'+str(i)+'/lab')for i in range(2,12)]:
  for f in d.iterdir():
   if f.suffix not in ('.hpp','.h','.py','.inc','.cpp','.md') or f.name.startswith(('publish','kit','archive','assemble')):continue
   if f.suffix=='.py'and d not in (lab,lab11) and f.name not in ['ten.py','nine.py','pack.py','streams.py','six.py','seven.py','eight.py','paper10.py','style10.py','book10.py','robust10.py']:continue
   files.add(f)
 for z in [pub11/'frozen.json',pub10/'frozen.json']:
  files.add(z);files.update((root/k).resolve()for k in json.loads(z.read_text())['files'])
 files.update((p/'e10-q2/ledger').glob('*.py'))
 files.update(tb11.glob('*.csv'));files.discard(tb11/'Strain16_0_0.csv')
 files.update(pub11.glob('*.json'));files.update(pub11.glob('*.md'));files.update(pub11.glob('*.xlsx'))
 files.update([t/'cohort.csv',d5/'tables/targets.csv',d5/'tables/bv_points.csv',d5/'meta/E10Probability.h',d5/'meta/family.h',work11/'TagNode.cpp',work11/'Stage11VLC.cpp',r11/'logs/range'])
 files.update(work11.glob('*.dat'));files.update(work11.glob('Pulse*.npz'))
 files.update(work/(k+'.txt')for k in ['train','select','check'])
 files.update(root/'path2/work'/k for k in ['TagReader.cpp','StageBin.cpp','StageVLC.cpp'])
 files.update(tb10/(k+'.csv')for k in ['verified_train','verified_select','verified_check','catalog','ctc','memory','bvi_bits','fresh_0_13','Btrain16_0_0'])
 files.update(root/t for t in ['path2/tables/arithmetic.csv','path10/release/SIR-D6-10.md','path9/release/SIR-D6-09.md','path8/release/SIR-D6-08.md','path7/release/SIR-D6-07.md','path6/release/SIR-D6-06.md'])
 out=pub11/'SIR-D6-11-materials.zip'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  idx=[]
  for f in sorted(files):
   assert f.is_file()and not f.is_symlink()and f.stat().st_size,f
   name=str(f.relative_to(p))
   if f.suffix in ('.csv','.cpp','.inc','.py','.hpp','.txt','.md','.json','.h'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',f.read_bytes()),f
   z.write(f,name);idx.append(sha(f)+'  '+name)
  z.writestr('README.md',note);idx.append(hashlib.sha256(note.encode()).hexdigest()+'  README.md')
  z.writestr('SHA256SUMS','\n'.join(idx)+'\n')
 with out.open('rb')as stream:os.fsync(stream.fileno())
 print('archive',len(files),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work11)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  for name in ['S00','B10','S00_4','B10_4','S00_8','B10_8']:(b/'path11/work'/(name+'.dat')).unlink()
  for cmd in [['python3','-B','path11/lab/restore11.py'],['python3','-B','path11/lab/verify11.py'],['python3','-B','-c','from eleven import build11;[build11(k,["-w"])for k in ("replay11","match11","range11","cross11","low11")]'],['path11/work/range11'],['python3','-B','path11/lab/make11.py',p/'e10-q2/HHI']]:
   print(cmd[0],cmd[1:2],flush=True);subprocess.run(cmd,cwd=b,env=env,check=True)
  for k in ['Read11','S00.dat','B10.dat','S00_8.dat','B10_8.dat']:assert sha(work11/k)==sha(b/'path11/work'/k),k
  print('restored',sha(work11/'Read11'))
if __name__=='__main__':build()

