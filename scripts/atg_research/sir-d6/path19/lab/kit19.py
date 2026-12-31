from nineteen import *
import zipfile,tempfile
note=r'''# SIR-D6-19　路径入口的条件读出

本轮材料在 `sir-d6/path19`，基础模型和之前版本的配套材料在其同级目录。阅读顺序为 `release/SIR-D6-19.md`、`release/SIR-D6-19.xlsx`、`release/frozen.json`。本包不含原片、事件轨迹、实验码流或可执行文件。研究版只改固定编码决策下的熵编码。未包含重新搜索视频编码决策的完整工程。

## 无原视频验证

在解压目录运行。建议使用与实验匹配的 Python、NumPy、GNU C++17、AVX2、BMI2 和 OpenMP。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 path19/lab/assign19.py
python3 path19/lab/port19.py
python3 path19/lab/verify19.py
python3 -c 'from nineteen import build19; [build19(k,["-w"]) for k in ("timer19","replay19","paired19")]'
```

`assign19.py` 从拟合汇总恢复五份选择掩码。`port19.py` 将中档的 49 B 固定掩码写入专用源码，生成读写器和原生接入点。`verify19.py` 复核模型身份、样本分区、离线费用、计时、四点积分、单点替换及传播分解。`paired19.cpp` 用两路状态读出同一事件，需要原轨迹。

## 原生研究程序

另需与本轮一致且已编译的 NJ3-Q2 567 工程对象。设置 HHI19 指向其 HHI 目录。同一终端按下列次序构建。D6_BUILD_PATH 可用于还原原编译目录映射。

```bash
python3 path15/lab/make15.py "$HHI19"
python3 path16/lab/make16.py Sum384 "$HHI19"
python3 path18/lab/make18.py "$HHI19"
python3 path19/lab/make19.py "$HHI19"
python3 path19/lab/port19.py build "$HHI19"
```

`ReadShared19` 是保留 Wave18 身份的接口对照。`ReadGate19` 是按中档掩码运行的冻结候选，只接受 0xD697。码流读取需在 sir-d6 根目录启动。原程序与原始输入恢复 Current。Gate19 沿用原接口，两个实验独立。

## 有原轨迹时的研究流程

- `scope19.cpp` 和 `priority19.py` 统计各任务费用。拟合只使用 19 个 BVI 片源，4 个片源用于对照。`skip19.cpp` 计算单独替换与删除路径的差异。`light19.cpp` 复核保留转移的不同操作。`timer19.cpp` 仅测预测阶段，`bridge19.py` 用八份已存开发流核验接口。
- `pre19.py` 做原生预检。`seal19.py` 冻结参数与代码。`charge19.py` 处理 35 条历史复核流。`ctc19.py`、`proof19.py`、`rd19.py`、`time19.py` 使用获准的 44 条旧短窗及六个计时点。这些环节需要原工作区的模型、参考程序、码流和轨迹，不会在上面列出的复算命令中启动。
- `tables/diagnosis.csv` 汇总各项干预，`phase_points.csv` 分离入口及后续费用，`ctc.csv` 和 `times.csv` 保存固定决策结果和原生计时。正式全帧和重新编码视频均未开展。
'''
def kit():
 prior=pub18/'SIR-D6-18-materials.zip';out=pub19/'SIR-D6-19-materials.zip'
 assert sha(prior)=='0e671efe76a3e4b5981c9cfd734fb993d6e356bcd6a0d0f64b6cd2a0c676f267'
 bundle=[u for u in lab19.iterdir()if u.suffix in ('.md','.hpp','.h','.py','.cpp','.inl')and not u.name.startswith(('publish','kit','archive','assembl'))]
 bundle+=[u for u in tb19.glob('*.csv') if 'removed'not in u.name and not u.name.startswith(('scope_','paired_'))]
 bundle+=[u for u in pub19.iterdir() if u.suffix in ('.md','.xlsx','.json')]
 bundle+=[work19/v for v in ['rules.dat','FrontBin.cpp','Vlc19.cpp']]
 bundle+=[work18/'Wave18/Stage18VLC.cpp']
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
   if n!='SHA256SUMS':write('README18.md'if n=='README.md'else n,v.read(n))
  write('README.md',note.encode());z.writestr('SHA256SUMS','\n'.join(idx)+'\n')
 with out.open('rb')as f:os.fsync(f.fileno())
 print('archive',len(idx),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work19)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  regen=['work/rules.dat','lab/route19.hpp','lab/replay19.cpp','lab/driver19.hpp','lab/decoder19.cpp','work/Vlc19.cpp']
  for f in regen:(b/'path19'/f).unlink()
  host=p/'e10-q2/HHI'
  for cmd in [['python3','-B','path19/lab/assign19.py'],['python3','-B','path19/lab/port19.py'],['python3','-B','path19/lab/verify19.py'],['python3','-B','-c','from nineteen import build19;[build19(k,["-w"])for k in ("timer19","replay19","paired19")]'],['python3','-B','path15/lab/make15.py',host],['python3','-B','path16/lab/make16.py','Sum384',host],['python3','-B','path18/lab/make18.py',host],['python3','-B','path19/lab/make19.py',host],['python3','-B','path19/lab/port19.py','build',host]]:
   print('run',cmd[0:3],flush=True);subprocess.run(cmd,cwd=b,env=env,check=True)
  for f in regen+['work/ReadGate19','work/ReadShared19']:assert sha(r19/f)==sha(b/'path19'/f),f
  print('restored',sha(work19/'ReadGate19'),sha(work19/'ReadShared19'))
if __name__=='__main__':kit()
