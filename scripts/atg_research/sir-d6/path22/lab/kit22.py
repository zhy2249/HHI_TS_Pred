from twentytwo import *
from pathlib import Path
import zipfile,hashlib,tempfile
readme=r'''# SIR-D6-22 等价运算与分段收益

先阅读 `sir-d6/path22/release/SIR-D6-22.md` 和同目录工作簿。附前一轮算法、数学推导、模型和构建材料。前一轮说明位于 `BASE21.md`。诊断探针使用外部概率行，仅用于定时定位。独立解码只运行 Fuse22、Reuse22 和相应基线。

## 无原视频复核

从解压目录运行，需 Python 3、NumPy、GNU C++17、AVX2、BMI2、OpenMP。表格复核不需要视频，编译原型需要相应 CPU。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=path22/lab:path21/lab:path20/lab:path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
mkdir -p path22/work path22/logs
python3 path22/lab/verify22.py
python3 path22/lab/report22.py
python3 path22/lab/book22.py
python3 -c 'from twentytwo import build22;[build22(k,["-w"])for k in ("exact22","life22","phase22","tail22","prior22","rows22")]'
```

## 原生等价实现

需与上一轮一致的 NJ3-Q2 567 参考工程及已编译的匹配库。HHI21 指向该工程的 HHI 目录。不同编译器、链接布局或编译路径会使可执行文件指纹不同。使用与原来相同的主机依赖和 D6_BUILD_PATH 映射可比较二进制身份。不要覆盖已有冻结资料。

```bash
python3 path21/lab/host21.py "$HHI21"
python3 path21/lab/make21.py "$HHI21"
python3 path21/lab/package21.py gen
python3 path21/lab/package21.py "$HHI21"
python3 -c 'from reuse22 import build;import sys;build(["Reuse22","Fuse22"],sys.argv[1])' "$HHI21"
path22/work/Fuse22 -b "$SPLIT21_BIN" --SEIDecodedPictureHash=1
```

0xD699 沿用既有 Split21 格式。普通 Current 和 567 由各自的原始程序解码。诊断程序不得用于生成新结果。

## 复跑边界

本包不含原视频、逐事件轨迹、实际码流、第三方库或可执行文件。重跑完整数据需原分区清单对应的 BVI 有序轨迹、节点、路径和符号归档以及原有 HHI 工程与冻结短流的本地目录。耗时不能仅由随包表格复测。

- `life22`、`exact22` 默认读取开发分区。`tail22 select train`、`prior22 select train`、`phase22 select train` 读取固定开发与拟合分区。调用 `stats22.py`、`tailstats22.py`、`paired22.py`、`windowgap22.py`、`head22.py` 汇总。
- `rows22 30 35 62 66 86 89 118 121`、`profile22.py`、`parts22.py`、`timer22.py test` 和 `window22.py test` 生成诊断资料。`native22.py test` 为独立 BVI 解码。诊断辅助程序和概率行可以再生成。
- `audit22.py` 在原实验路径使用先前清单、库和码流，检查指纹，只读解码。`audit22.py verify` 复核日志，`time22.py` 汇总，`slices22.py`、`mass22.py` 拆分实际码流。标准化讨论使用完整报告中的约束。本次不需要提交全帧任务。
'''
def run():
 base=pub21/'SIR-D6-21-materials.zip'
 assert sha(base)=='c7140947f4ba035292cc5fb2490f3bcf6cc0b4713585c150bf7457036de6c100'
 extras=[k for k in lab22.iterdir()if k.suffix in ('.py','.cpp','.hpp','.md')and not k.name.startswith(('kit','publish'))]
 extras+=list(tb22.glob('*.csv'))+list(pub22.glob('*.json'))+list(pub22.glob('*.xlsx'))+list(pub22.glob('*.md'))+[root/'path2/tables/panel.csv',root/'path2/lab/streams.py']
 path=pub22/'SIR-D6-22-materials.zip'
 items={}
 with zipfile.ZipFile(base)as src,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as out:
  def emit(n,b):
   assert not n.startswith('/')and '..'not in n.split('/')and n not in items,n
   items[n]=hashlib.sha256(b).hexdigest()
   out.writestr(n,b)
  for n in src.namelist():
   if n=='SHA256SUMS':continue
   emit(n if n!='README.md'else 'BASE21.md',src.read(n))
  emit('README.md',readme.encode())
  for f in sorted(extras):
   name=str(f.relative_to(p));b=f.read_bytes()
   if f.suffix!='.xlsx':assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',b),f
   if name in items:assert sha(f)==items[name]
   else:emit(name,b)
  out.writestr('SHA256SUMS',''.join(v+'  '+k+'\n'for k,v in items.items()))
 with path.open('rb')as f:os.fsync(f.fileno())
 print('saved',len(items),path.stat().st_size,sha(path),flush=True)
 with tempfile.TemporaryDirectory(dir=work22)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join('path%d/lab'%k for k in range(22,5,-1))+':lab')
  (b/'path22/work').mkdir(exist_ok=True)
  host=p/'e10-q2/HHI'
  def run0(*cmd):
   print('RUN',str(cmd[0])[:37],flush=True)
   subprocess.run(['python3',*cmd],cwd=b,env=env,check=True)
  run0('path22/lab/verify22.py')
  run0('path22/lab/report22.py');assert sha(b/'path22/release/SIR-D6-22.md')==sha(pub22/'SIR-D6-22.md')
  run0('path22/lab/book22.py')
  run0('-c','from twentytwo import build22;[build22(k,["-w"])for k in ("exact22","life22","phase22","tail22","prior22","rows22")]')
  run0('path21/lab/host21.py',host)
  run0('path21/lab/make21.py',host);run0('path21/lab/package21.py','gen');run0('path21/lab/package21.py',host)
  run0('-c','from reuse22 import build;import sys;build(["Reuse22","Fuse22"],sys.argv[1])',host)
  for name in ('Reuse22','Fuse22'):assert sha(work22/name)==sha(b/'path22/work'/name)
  print('BOTH READERS BYTE IDENTICAL')
if __name__=='__main__':run()
