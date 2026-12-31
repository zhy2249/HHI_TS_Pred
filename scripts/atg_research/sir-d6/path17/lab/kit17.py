from seventeen import *
import tempfile,zipfile
note=r'''# SIR-D6-17　预测误差与在线状态

报告、工作簿和三套模型身份在 `sir-d6/path17/release`。该包继承前轮相关源码、参数和小规模验证资料，包含本轮 BVI 汇总统计、已训练检查点和定点反馈参数。无原片、编码轨迹和业务码流。

## 无原视频复算

在解压目录执行。使用与研究时匹配的 Python、NumPy、GNU C++17、OpenMP、AVX2 和 BMI2 环境。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 path17/lab/restore17.py
python3 path17/lab/verify17.py
python3 path17/lab/bounds17.py
python3 -c 'from seventeen import build17; [build17(k,["-w"]) for k in ("example17","loop17","replay17","match17","stability17")]'
path17/work/example17
path17/work/loop17
```

`restore17.py` 从拟合源统计复核方向，再由浮点检查点恢复三个发布的定点反馈模型，逐一比对冻结清单。`verify17.py` 复算四点曲线、单点替换、计时及训练分区。`bounds17.py` 以逐任务记录复核连续近似的稳定性界。无参数 `loop17` 执行小样本梯度核对。由头拟合需要原始的有序数据。

## 研究解码器

在同一终端设置 HHI17 为匹配的 NJ3-Q2 567 工程 HHI 目录，须已有本轮使用的参考构建及对象。以下命令链接研究原型。D6_BUILD_PATH 可以设为原 sir-d6 的编译根目录，以比对内嵌源路径。

```bash
python3 path15/lab/make15.py "$HHI17"
python3 path16/lab/make16.py Sum384 "$HHI17"
python3 path17/lab/make17.py "$HHI17"
```

Read17Pair17、Read17Lean17、Read17One17 分别要求 0xD691、0xD692、0xD693，使用 Arc384 地址、Sum384 基表及各自的反馈模型。Current 由原程序与原码流恢复。完整编码器模式搜索与正式测试不在本包范围。

## 需原实验输入的环节

- `mom17.cpp` 和 `learn17.py` 用于拟合方向，`loop17.cpp` 在事件序列上拟合，`engine17.py`、`enable17.py` 做定点化与紧凑组织。`active17.cpp` 与 `cost17.cpp` 用于比对展开和紧凑表示。
- `seal17.py` 核对训练集、开发集和冻结参数，`replay17.cpp` 按给定路径产生整数码流，`ctc17.py`、`proof17.py` 用于原生复核，`time17.py` 用于同核交替计时。实际重放和重新计时需原工作区的码流及顺序缓存。所有结果的统计范围见报告。
'''
def kit():
 prior=pub16/'SIR-D6-16-materials.zip';out=pub17/'SIR-D6-17-materials.zip'
 assert sha(prior)=='047502faa5fdcc076b351644a121c7b0c0b29cf60cd30f624369258291be3cba'
 bundle=[u for u in lab17.iterdir()if u.suffix in ('.md','.hpp','.py','.cpp','.inl')and not u.name.startswith(('publish','kit','archive','assembl'))]
 bundle+=[u for u in tb17.glob('*.csv') if 'removed'not in u.name]
 bundle+=[u for u in pub17.iterdir() if u.suffix in ('.md','.xlsx','.json')]
 bundle+=[work17/(k+'.bin')for k in ['Pair17','Lean17','One17']]
 for pattern in ['model_*_16_*.fp','trial_*.int','train17a.mom','train19a.mom','*.params']:bundle+=list(work17.glob(pattern))

 with zipfile.ZipFile(prior)as v,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  idx=[];names=set()
  def write(n,b):
   if n in names:
    assert hashlib.sha256(b).hexdigest()+'  '+n in idx;return
   z.writestr(n,b);names.add(n);idx.append(hashlib.sha256(b).hexdigest()+'  '+n)
  for f in sorted(bundle):
   assert f.is_file()and not f.is_symlink()and f.stat().st_size
   name=str(f.relative_to(p))
   if f.suffix in ('.csv','.cpp','.inc','.py','.hpp','.txt','.md','.json','.h','.inl'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',f.read_bytes()),f
   write(name,f.read_bytes())
  for n in v.namelist():
   if n!='SHA256SUMS':write('README16.md'if n=='README.md'else n,v.read(n))
  write('README.md',note.encode());z.writestr('SHA256SUMS','\n'.join(idx)+'\n')
 with out.open('rb')as f:os.fsync(f.fileno())
 print('archive',len(idx),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work17)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  heads=['Pair17','Lean17','One17'];regen=['work/'+k+'.bin' for k in heads]
  for f in regen:(b/'path17'/f).unlink()
  host=p/'e10-q2/HHI'
  for cmd in [['python3','-B','path17/lab/restore17.py'],['python3','-B','path17/lab/verify17.py'],['python3','-B','path17/lab/bounds17.py'],['python3','-B','-c','from seventeen import build17;[build17(k,["-w"])for k in ("example17","loop17","replay17","match17","stability17")]'],['path17/work/example17'],['path17/work/loop17'],['python3','-B','path15/lab/make15.py',host],['python3','-B','path16/lab/make16.py','Sum384',host],['python3','-B','path17/lab/make17.py',host]]:
   print('run',cmd[0:3],flush=True);subprocess.run(cmd,cwd=b,env=env,check=True)
  for f in regen+['work/Read17'+k for k in heads]:assert sha(r17/f)==sha(b/'path17'/f),f
  print('restored',*[sha(work17/('Read17'+k))for k in heads])
if __name__=='__main__':kit()
