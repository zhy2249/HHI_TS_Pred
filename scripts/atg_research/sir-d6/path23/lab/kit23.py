from twentythree import *
from pathlib import Path
import zipfile,hashlib,tempfile
readme=r'''# SIR-D6-23 读写共享反馈

报告和 18 页工作簿位于 `sir-d6/path23/release/`。本包含前两轮构建材料与说明 BASE21.md、BASE22.md，包含本轮训练与验证程序、统计量、冻结检查点、紧凑模型和已核验的派生结果。不含原视频、业务码流、逐事件原始记录、第三方 HHI 工程、库或可执行文件。

## 无视频复算和参数恢复

需要 Python 3、NumPy、GNU C++17、OpenMP、AVX2 和 BMI2。解压后从根目录执行。相对路径需保持不变。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=path23/lab:path22/lab:path21/lab:path20/lab:path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
mkdir -p path23/work path23/logs
python3 path23/lab/restore23.py
python3 path23/lab/verify23.py
python3 path23/lab/report23.py
python3 path23/lab/book23.py
python3 -c 'from twentythree import build23; [build23(k,["-w"]) for k in ("replay23","scalar23","auditgrad23","moment23","grad23","pulse23","root23")]'
path23/work/auditgrad23
```

参数可从已训练的检查点、坐标和上一轮参数重建。`restore23.py` 比较所有派生文件，缺文件才写入。`verify23.py` 从明细复算统计、稳定性、四点和时间，不能代替对原始图像的校验。

## 构建四种原生解码器

另需原有 NJ3-Q2 567 的 HHI 目录及其相应预编译对象，HHI23 指向此 HHI 目录。程序指纹随编译器、链接器、编译路径及已有库变化。保持原环境时，可令 D6_BUILD_PATH 为旧的 sir-d6 绝对路径来匹配嵌入编译路径。

```bash
python3 path21/lab/host21.py "$HHI23"
python3 path21/lab/make21.py "$HHI23"
python3 path21/lab/package21.py gen
python3 path21/lab/package21.py "$HHI23"
python3 path23/lab/make23.py "$HHI23"
path23/work/Pulse23/ReadPulse23 -b "$PULSE23_BIN" --SEIDecodedPictureHash=1
```

其它三个原型用同名目录和 Read 前缀。各自只接受 `cards.csv` 所绑定的新标识。保留原 Current 和 567 可执行文件。所有原型从 sir-d6 根目录运行。

## 从真实轨迹重新拟合

重新拟合或再次测时另需原归档目录、对应 BVI 文件与有序事件、节点、地址和符号位置记录，以及历史参考程序和短流。仅在独立实验副本操作。训练顺序如下。

1. 用 `build23` 构建各同名 C++ 程序。`moment23 select train` 后运行 `basis23.py` 和 `quant23.py`。训练只使用 train，select 单独计量与选型。`screen23 basis select` 复核初始模型。
2. `grad23 6 140 151 143 30 120` 和 `trials23.py pool small` 生成带双历史的初始对照，`codes23.py` 为低精度对照。`trial23` 使用同一观察顺序比较批次时钟。仅单记忆模式与单记忆训练匹配。
3. 运行 `sparse23.py shared cheap eight variable`、`train23.py` 后重编 `pulse23`，执行 `pulse23 7 1 3 5 7 0`。`root23.py batch` 生成整数控制。`root23 root select one` 对应可变遗忘率，只有 36 至 44 号使用该布局。无第三参数的 `root23 root select` 对应固定分配，须排除 36 至 44 号。交叉错误的布局不是候选。`effects.csv` 已明确可用的比较。
4. `make23.py gen` 重建冻结模型，`cross23 select`、`scalar23` 与 `auditgrad23` 各自核对地址压紧、独立整数公式与反传。完整脚本顺序见源码。模型身份与证据见 `frozen.json` 及 `matrix23.json`。
5. 原有验证环境下 `bvi23.py dev`、`seal23.py`、`bvi23.py check`、`ctc23.py`、`rd23.py`、`proof23.py` 和 `clock23.py` 处理原来的开发、历史复核和冻结窗口。`time23.py`、`rate23.py`、`results23.py` 输出派生表。章节所列的类、QP、计量分母和时间窗口不可混用。

不需要额外全帧或服务器任务。
'''
def package():
 base=pub22/'SIR-D6-22-materials.zip'
 assert sha(base)=='fe04044def850b7e33bdf9d9f2fe5c42595f78daf558c3d4abab984e3b5eed8f'
 extras=[k for k in lab23.iterdir()if k.suffix in ('.py','.cpp','.hpp','.md','.inl')and not k.name.startswith(('kit','publish'))]
 extras+=list(tb23.glob('*.csv'))+list(pub23.glob('*.json'))+list(pub23.glob('*.xlsx'))+list(pub23.glob('*.md'))
 for pattern in ('*.f32','*.u8','*.u16','*.keys','*.state','*.gram','*.int','*.data','core*P.bin','core*P.bin.pulse'):
  extras+=list(work23.glob(pattern))
 path=pub23/'SIR-D6-23-materials.zip';items={}
 with zipfile.ZipFile(base)as src,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as out:
  def emit(n,b):
   assert '..'not in n.split('/')and not n.startswith('/')and n not in items,n
   items[n]=hashlib.sha256(b).hexdigest();out.writestr(n,b)
  for n in src.namelist():
   if n!='SHA256SUMS':emit(n if n!='README.md'else 'BASE22.md',src.read(n))
  emit('README.md',readme.encode())
  for f in sorted(set(extras)):
   b=f.read_bytes();n=str(f.relative_to(p))
   if f.suffix in ('.py','.md','.cpp','.hpp','.csv','.inl','.json'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',b),f
   emit(n,b)
  out.writestr('SHA256SUMS',''.join(v+'  '+k+'\n'for k,v in items.items()))
 with path.open('rb')as f:os.fsync(f.fileno())
 print('saved',len(items),path.stat().st_size,sha(path),flush=True)
 return path
def check(path):
 with tempfile.TemporaryDirectory(dir=work23)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join('path%d/lab'%k for k in range(23,5,-1))+':lab')
  host=p/'e10-q2/HHI'
  def run0(*cmd):
   print('RUN',str(cmd[0])[:37],flush=True)
   subprocess.run(['python3',*cmd],cwd=b,env=env,check=True)
  # Remove only the derived copies in this disposable integrity-check directory.
  files=['lab/'+q for q in ('link23.hpp','bank23.hpp','replay23.cpp','readout23.cpp','Prior168.inl')]+['work/'+q for q in ('core42P.bin','core42P.bin.pulse','core30P.bin','core30P.bin.pulse','Prior168.data','root.int')]
  for x in files:(b/'path23'/x).unlink()
  run0('path23/lab/restore23.py')
  for x in files:assert sha(b/'path23'/x)==sha(r23/x)
  run0('path23/lab/verify23.py')
  run0('path23/lab/report23.py');assert sha(b/'path23/release/SIR-D6-23.md')==sha(pub23/'SIR-D6-23.md')
  run0('path23/lab/book23.py')
  run0('-c','from twentythree import build23;[build23(k,["-w"]) for k in ("replay23","scalar23","auditgrad23","moment23","grad23","pulse23","root23")]')
  subprocess.run(['path23/work/auditgrad23'],cwd=b,env=env,check=True)
  run0('path21/lab/host21.py',host);run0('path21/lab/make21.py',host)
  run0('path21/lab/package21.py','gen');run0('path21/lab/package21.py',host);run0('path23/lab/make23.py',host)
  for q in tab23('cards'):
   f=q['name']+'/Read'+q['name'];assert sha(work23/f)==sha(b/'path23/work'/f),f
  print('all 11 derived files and 4 native readers byte identical')
if __name__=='__main__':check(package())
