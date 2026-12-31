from eighteen import *
import tempfile,zipfile
from restore18 import seeds
note=r'''# SIR-D6-18　共享读出方向与可选择的状态转移

本轮报告、工作簿、冻结清单和实测程序身份在 `sir-d6/path18/release`。本包保留往轮相关研究代码和验证材料，提供本轮整数模型、初始码本、BVI 拟合汇总量和各步累积梯度。未附原始视频、逐事件训练轨迹、码流或可执行文件。

## 无视频验证

从解压目录开始，建议使用原项目匹配的 Python、NumPy、GNU C++17、AVX2、BMI2 和 OpenMP。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 path18/lab/restore18.py
python3 path18/lab/verify18.py
python3 path18/lab/ranges18.py
python3 -c 'from eighteen import build18; [build18(k,["-w"]) for k in ("example18","replay18","match18")]'
path18/work/example18
```

`restore18.py` 用拟合汇总重算控制与方向，利用已保存的每轮反向梯度重建离散输入表，由初始更新码本、节点表、反馈参数组装模型。脚本会校验已有的冻结字节或在缺失时恢复它们。`verify18.py` 复算 275 条直接曲线、1,100 个单点替换和时间。`ranges18.py` 检查当前整数参数的幅度界。算例校验逐维乘法、查表、取整和重置。

## 原生解码

在同一终端设置 HHI18 为对应 NJ3-Q2 567 工程 HHI 的绝对路径。需要同一版本已经编译的参考工程对象。D6_BUILD_PATH 可指定原 sir-d6 路径以比较可执行文件内嵌的源码位置。

```bash
python3 path15/lab/make15.py "$HHI18"
python3 path16/lab/make16.py Sum384 "$HHI18"
python3 path18/lab/make18.py "$HHI18"
```

研究解码器由 sir-d6 根目录启动。Read18Wave18、Read18Byte18、Read18Swift18 各认一个身份，分别为 0xD694、0xD695 和 0xD696。Current 用原程序和原码流恢复。包内没有改动搜索或重新编码视频的工程。

## 原实验输入与顺序

1. `factor18.py`、`orientation18.py` 和 `actions18.py` 使用第 15 轮聚合度量初始化输入及转移。保留了实际入选的初始码本和完整生成过程。
2. `collect18.cpp` 在 77 条 BVI 拟合流上形成条件二次型，`basis18.py` 投影到硬件所用的整数集合。`tangent18.cpp` 传播状态误差，`trajectory18.py` 迭代拟合。重新生成每一步的梯度需要原有序训练数据。
3. `paths.csv`、`verified_select.csv` 和 `precheck.csv` 记录开发及原生预检。`seal18.py` 核验三套冻结参数。复核阶段 `charge18streams.py` 处理过去留作复核的 35 条 BVI 码流。
4. `ctc18.py`、`proof18.py` 和 `time18.py` 需要原实验工作区的短窗码流、轨迹和参考程序。当前材料适用于定点复算与结果核验。原生实验属于固定决策短窗验证，无正式全帧结果。
'''
def kit():
 prior=pub17/'SIR-D6-17-materials.zip';out=pub18/'SIR-D6-18-materials.zip'
 assert sha(prior)=='e14dc1992f0bd315ccce6a844dda29c62d4d090ed2f04148c287405fa0fe2319'
 bundle=[u for u in lab18.iterdir()if u.suffix in ('.md','.hpp','.py','.cpp','.inl')and not u.name.startswith(('publish','kit','archive','assembl'))]
 bundle+=[u for u in tb18.glob('*.csv') if 'removed'not in u.name]
 bundle+=[u for u in pub18.iterdir() if u.suffix in ('.md','.xlsx','.json')]
 bundle+=[work18/(k+'.bin')for k in ['Wave18','Byte18','Swift18','Gate18']]
 bundle+=[work18/v for v in seeds]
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
   if n!='SHA256SUMS':write('README17.md'if n=='README.md'else n,v.read(n))
  write('README.md',note.encode());z.writestr('SHA256SUMS','\n'.join(idx)+'\n')
 with out.open('rb')as f:os.fsync(f.fileno())
 print('archive',len(idx),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work18)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  heads=['Wave18','Byte18','Swift18'];regen=['work/'+k+'.bin' for k in heads+['Gate18']]
  for f in regen:(b/'path18'/f).unlink()
  host=p/'e10-q2/HHI'
  for cmd in [['python3','-B','path18/lab/restore18.py'],['python3','-B','path18/lab/verify18.py'],['python3','-B','path18/lab/ranges18.py'],['python3','-B','-c','from eighteen import build18;[build18(k,["-w"])for k in ("example18","replay18","match18")]'],['path18/work/example18'],['python3','-B','path15/lab/make15.py',host],['python3','-B','path16/lab/make16.py','Sum384',host],['python3','-B','path18/lab/make18.py',host]]:
   print('run',cmd[0:3],flush=True);subprocess.run(cmd,cwd=b,env=env,check=True)
  for f in regen+['work/Read18'+k for k in heads]:assert sha(r18/f)==sha(b/'path18'/f),f
  print('restored',*[sha(work18/('Read18'+k))for k in heads])
if __name__=='__main__':kit()
