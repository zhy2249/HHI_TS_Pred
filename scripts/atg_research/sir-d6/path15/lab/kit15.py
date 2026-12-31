from fifteen import *
import tempfile,zipfile
note=r'''# SIR-D6-15 联合读出、写回与校准

报告及工作簿在 `sir-d6/path15/release`，新增 C++ 与 Python 原型在 `sir-d6/path15/lab`。程序 Read15 支持 Arc384 和 Arc512。`path15/tables` 为开发及复核明细。包括前两轮复核基础。没有视频、完整码流、原始逐事件轨迹或编译产物。

## 从汇总统计复算

建议与本轮相同的 Linux x86-64、AVX2、BMI2、GCC、Python 及 NumPy 环境。模型生成使用浮点线性代数。换数学库、处理器或并行规约可能改变舍入边界，运行端以冻结的定点权值及其指纹为准。独立解压目录运行以下命令。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 path15/lab/restore15.py
python3 path15/lab/verify15.py
python3 -c 'from fifteen import build15; [build15(k,["-w"]) for k in ("example15","metric15","learn15","match15","replay15")]'
path15/work/example15
```

恢复使用 BVI 19 源的第一阶段汇总矩阵与两份第二阶段汇总矩阵。第二阶段统计由已经固定组结构的历史轨迹产生，复算时不需要原视频。验证程序重新计算 198 条曲线、792 次单点替换、计时和实际费用。复核不是脱离原工程进行新视频编码。

## 需要既有工作区的入口

- `metric15.cpp` 从 77 条拟合轨迹抽取读出及转移矩阵。`basis15.py` 进行一致性校验。`join15.py`、`precision15.py` 负责分组和整数化，`merge15.py` 生成组合，`learn15.cpp` 重建每种组合的读出统计。`compact15.py`、`rank15.py` 和 `export15.py` 计算共享残差并导出参数。开发分支的中间 .dat 与 .mom 可重建。
- `arc15.hpp` 是直接读紧凑参数的运行实现。`python3 path15/lab/make15.py /实际路径/e10-q2/HHI` 链接原 NJ3-Q2 567 宿主及已编译对象。运行目录为 sir-d6，命令形如 `path15/work/Read15 -b 已封装的Arc码流 --SEIDecodedPictureHash=1`。使用原始 Current 解码器与原流回退。
- `match15.cpp`、`charge15.py`、`ctc15.py`、`time15.py`、`proof15.py` 依赖历史工作区的原始信号、码流和既有记录。原生测试不能仅依靠这个材料包。`D6_BUILD_PATH` 用于源绝对路径的复核映射。
'''
def kit():
 prior=pub14/'SIR-D6-14-materials.zip';out=pub15/'SIR-D6-15-materials.zip'
 assert sha(prior)=='22ede9dfee7f690b3a1ee142dd0a3323ac235b1f04e8cfb27c45decdfa612616'
 bundle=[u for u in lab15.iterdir()if u.suffix in ('.md','.hpp','.py','.cpp')and not u.name.startswith(('publish','kit','archive'))]
 bundle+=[u for u in tb15.glob('*.csv')if 'removed'not in u.name]
 bundle+=[u for u in pub15.iterdir()if u.suffix in('.md','.xlsx','.json')]
 bundle+=[tb12/'sites_check.csv',tb12/'sites_ctc.csv']
 bundle+=[work15/k for k in ['Arc384.dat','Arc512.dat','moments.npz','A512_0_train.mom','B384_0_train.mom','TagNode.cpp','Stage15VLC.cpp']]
 with zipfile.ZipFile(prior)as v,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  idx=[]
  def write(n,b):
   z.writestr(n,b);idx.append(hashlib.sha256(b).hexdigest()+'  '+n)
  for f in sorted(bundle):
   assert f.is_file()and not f.is_symlink()and f.stat().st_size
   if f.suffix in ('.csv','.cpp','.inc','.py','.hpp','.txt','.md','.json','.h'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',f.read_bytes()),f
   write(str(f.relative_to(p)),f.read_bytes())
  for n in v.namelist():
   if n!='SHA256SUMS':write('README14.md'if n=='README.md'else n,v.read(n))
  write('README.md',note.encode());z.writestr('SHA256SUMS','\n'.join(idx)+'\n')
 with out.open('rb')as f:os.fsync(f.fileno())
 print('archive',len(idx),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work15)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  for f in ['Arc384.dat','Arc512.dat']:(b/'path15/work'/f).unlink()
  for cmd in [['python3','-B','path15/lab/restore15.py'],['python3','-B','path15/lab/verify15.py'],['python3','-B','-c','from fifteen import build15;[build15(k,["-w"])for k in ("example15","metric15","learn15","match15","replay15")]'],['path15/work/example15'],['python3','-B','path15/lab/make15.py',p/'e10-q2/HHI']]:
   print('run',cmd[0:3],flush=True);subprocess.run(cmd,cwd=b,env=env,check=True)
  for k in ['work/Read15','work/Arc384.dat','work/Arc512.dat']:assert sha(r15/k)==sha(b/'path15'/k),k
  print('restored',sha(work15/'Read15'))
if __name__=='__main__':kit()
