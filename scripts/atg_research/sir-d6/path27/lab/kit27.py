from twentyseven import *
import zipfile,tempfile,hashlib
readme=r'''# SIR-D6-27　按未来代价共享读写参数

从 `sir-d6/path27/release/SIR-D6-27.md` 和同目录工作簿开始。上轮材料说明见 `BASE26.md`。权值从 BVI-DVC 统计复算，读写程序在原 567 配套 HHI 环境构建。这里只含研究原型、恢复代码、汇总统计、示例、模型和报告。未收入视频、业务码流、完整逐事件轨迹、HHI 私有库或正式编码作业。

## 独立复算

环境为 GNU C++17、AVX2、OpenMP、小端整数、Python 3.10 和 NumPy。先在解压根目录执行以下命令。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=path27/lab:path26/lab:path25/lab:path24/lab:path23/lab:path22/lab:path21/lab:path20/lab:path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
mkdir -p path27/work path27/logs
python3 path27/lab/restore27.py
python3 path27/lab/verify27.py
python3 path27/lab/draft27.py
python3 path27/lab/book27.py
python3 -c 'from twentyseven import build27; build27("replay27",["-w"]); build27("layout27",["-w"])'
```

`restore27.py` 从训练得到的轨迹二次型、梯度和投影统计恢复配对写回、受限的读出选择、整流共享参数和四个紧凑程序所用模型。`verify27.py` 检查可达性、权值与窗口还原、机制对照、留出和四点结果、计时及记录间的一致性。独立复算不重新读取视频。完整重测需要另有原轨迹、原码流、程序和构建环境。

## 在配套 HHI 上构建

另需 NJ3-Q2 实验 567 的 HHI 源码与同一编译配置的库，HHI27 指向该 HHI 目录。原系统使用 x86-64、AVX2、BMI2 和小端整数。若需在同一主机比较可执行文件指纹，可用 D6_BUILD_PATH 把解压路径映射回原 sir-d6 编译根。

```bash
python3 path21/lab/host21.py "$HHI27"
python3 path21/lab/make21.py "$HHI27"
python3 path21/lab/package21.py gen
python3 path21/lab/package21.py "$HHI27"
python3 path27/lab/make27.py "$HHI27"
path27/work/Joint27/ReadJoint27 -b "$JOINT27_BIN" --SEIDecodedPictureHash=1
```

对应程序只读匹配身份。Twin27、Cell27、Joint27、Pair27 分别使用 0xD6E1、0xD6E2、0xD6E3、0xD6E4。恢复基线要用原重训练 Current 的原程序和码流。配套原型覆盖整数写入、独立回读和原生解码，未修改编码搜索器。验证以上命令还需对应的外部测试码流。

## 原始输入与诊断

1. BVI-DVC 训练、开发、留出分别使用 19/77、4/25、6/35 个片源与流。`setids27.py` 提取参考上下文范围，`mark27.cpp` 核对状态可达性。`factor27.cpp` 及 `factor27.py` 执行反事实状态干预及汇总，`metric27.cpp` 记录按历史位置的样本二次型。`frame27.py` 核对并分层统计。
2. `actor27.py`、`trial27.py`、`refine27.py` 拟合首批码本及读出选择，`trial27.cpp` 进行展开参数重放。`adjoint27.cpp` 求训练集误差梯度，`correct27.py`、`tune27.py`、`trust27.py` 生成校正及其对照。`cross27.py` 和生成的原型核对不同编号之间的叠加。`system27.py` 从 `system27.cpp` 的管道构造共享方程，`joint27.py`、`pair27.py` 产生联合参数，后者使用 `pair27.cpp` 验证。原训练阶段的逐事件轨迹和原视频均不随材料分发。
3. `pack27.py`、`core27.py`、`emit27.py` 生成紧凑文件和程序源码。`expand27.py` 独立还原每个地址对应的读出、两个真值分支和每一通道。`example27.cpp` 复算已有开发流的实际例子。`layout27.cpp` 核验模型与对象大小。
4. `bvi27.py dev` 与 `audit27.py` 作开发预检。`seal27.py` 冻结，`bvi27.py check` 复核旧数据，`reviewb27.py` 汇总。`ctc27.py` 和 `proof27.py` 处理 44 个既有短窗。`rd27.py` 调用项目四点函数。`clock27.py`、`time27.py` 使用预定六点。没有全帧、服务器或 DQ8 操作。
'''
def package():
 base=pub26/'SIR-D6-26-materials.zip'
 assert sha(base)=='f0391ba8ff1e81c2da117774c33c3b611765a2c6e9b606c1622ddf38718dc486'
 extra=[k for k in lab27.iterdir()if k.suffix in ('.py','.cpp','.hpp','.md','.inl')and not k.name.startswith(('kit','publish','maker'))]
 extra+=list(tb27.glob('*.csv'))+list(pub27.glob('*.json'))+list(pub27.glob('*.xlsx'))+list(pub27.glob('*.md'))
 for ext in ('*.i16','*.moment','*.f64','*.npz','*.blob','*.bin','*.pulse'):extra+=list(work27.glob(ext))
 path=pub27/'SIR-D6-27-materials.zip';items={}
 with zipfile.ZipFile(base)as src,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as out:
  def emit(n,b):
   assert '..'not in n.split('/')and not n.startswith('/')and n not in items,n
   items[n]=hashlib.sha256(b).hexdigest();out.writestr(n,b)
  for n in src.namelist():
   if n!='SHA256SUMS':emit(n if n!='README.md'else 'BASE26.md',src.read(n))
  emit('README.md',readme.encode())
  for f in sorted(set(extra)):
   b=f.read_bytes();n=str(f.relative_to(p))
   if f.suffix in ('.py','.md','.cpp','.hpp','.csv','.inl','.json'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',b),f
   emit(n,b)
  out.writestr('SHA256SUMS',''.join(v+'  '+k+'\n'for k,v in items.items()))
 with path.open('rb')as h:os.fsync(h.fileno())
 print('saved',len(items),path.stat().st_size,sha(path),flush=True)
 return path
def check(path):
 with tempfile.TemporaryDirectory(dir=work27)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join('path%d/lab'%i for i in range(27,5,-1))+':lab')
  host=p/'e10-q2/HHI'
  def run0(*cmd):
   print('RUN',str(cmd[0])[:33],flush=True)
   subprocess.run(['python3',*cmd],cwd=b,env=env,check=True)
  files=['lab/'+q for q in ('bank27.hpp','joined27.hpp','readout27.cpp','replay27.cpp','make27.py','audit27.py','bvi27.py','pair27.cpp','pair27.hpp')]+['work/'+k for k in ('joint.npz','trust.npz','trust.i16','reduced.npz','reduced.i16','pair.i16')]+['work/'+v['model']+e for v in tab27('cards')for e in ('','.pulse')]
  for x in files:(b/'path27'/x).unlink()
  run0('path27/lab/restore27.py')
  for x in files:assert sha(b/'path27'/x)==sha(r27/x),x
  run0('path27/lab/verify27.py')
  run0('path27/lab/draft27.py');assert sha(b/'path27/release/SIR-D6-27.md')==sha(pub27/'SIR-D6-27.md')
  run0('path27/lab/book27.py')
  run0('-c','from twentyseven import build27;[build27(n,["-w"]) for n in ("replay27","layout27")]')
  assert subprocess.check_output(['path27/work/layout27'],cwd=b,env=env)==(tb27/'layout.csv').read_bytes()
  run0('path21/lab/host21.py',host);run0('path21/lab/make21.py',host)
  run0('path21/lab/package21.py','gen');run0('path21/lab/package21.py',host)
  run0('path27/lab/make27.py',host)
  for q in tab27('cards'):
   f=q['name']+'/Read'+q['name'];assert sha(work27/f)==sha(b/'path27/work'/f),f
  print('verified',len(files),'restored files and 4 readers byte for byte')
if __name__=='__main__':check(package())
