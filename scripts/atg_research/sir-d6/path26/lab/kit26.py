from twentysix import *
import zipfile,tempfile,hashlib
readme=r'''# SIR-D6-26　共享整数刻度与双窗口向量字典

从 `sir-d6/path26/release/SIR-D6-26.md` 和同目录工作簿开始。上轮材料说明见 `BASE25.md`。权值从 BVI-DVC 统计复算，读写程序在原 567 配套 HHI 环境构建。这里只含研究原型、恢复代码、汇总统计、示例、模型和报告。未收入视频、业务码流、完整逐事件轨迹、HHI 私有库或正式编码作业。

## 独立复算

环境为 GNU C++17、AVX2、OpenMP、小端整数、Python 3.10 和 NumPy。先在解压根目录执行以下命令。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=path26/lab:path25/lab:path24/lab:path23/lab:path22/lab:path21/lab:path20/lab:path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
mkdir -p path26/work path26/logs
python3 path26/lab/restore26.py
python3 path26/lab/verify26.py
python3 path26/lab/draft26.py
python3 path26/lab/book26.py
python3 -c 'from twentysix import build26; build26("replay26",["-w"]); build26("layout26",["-w"])'
```

`restore26.py` 使用输入表、拟合片源汇总的二阶权重矩阵及地址重建 30 组整数表和 25 组分量码本试验，再重新构造四个实际候选。`verify26.py` 检验码字、可达范围、等价性、消融与短窗 BD-rate，计时数据由原始逐轮值重新统计。自带的训练与开发矩阵还可供 `project26.py` 复算低秩试验。原始重建和计时需另有原始输入。

## 配套 HHI 参考工程

需要 NJ3-Q2 的 567 版本 HHI 源码、对应预编译库、编译选项和 CMake 输出，HHI26 是该 HHI 目录。应用程序指纹还取决于编译器与绝对路径。D6_BUILD_PATH 可用于将当前 sir-d6 目录映射回原始构建位置。

```bash
python3 path21/lab/host21.py "$HHI26"
python3 path21/lab/make21.py "$HHI26"
python3 path21/lab/package21.py gen
python3 path21/lab/package21.py "$HHI26"
python3 path26/lab/make26.py "$HHI26"
path26/work/Wide26/ReadWide26 -b "$WIDE26_BIN" --SEIDecodedPictureHash=1
```

原型按相对路径读取已冻结的模型。WIDE26_BIN 必须携带 0xD6D2。其它三个对应 0xD6D1、0xD6D3、0xD6D4。不得混读，恢复基线时用原始 Current 程序与原始流。`matrix26.json` 中 Joint24 为旧码流归档对应的 R1，`sections.csv` 和 `times.csv` 记录同码流 R2 的实际计时程序。

## 依赖历史轨迹的步骤

各阶段输入沿用上一轮目录，另需原 BVI-DVC 历史轨迹、原码流和 44 条固定窗口轨迹。`collect26.cpp` 和 `words26.cpp` 只从训练、开发分区采集。`measure26.py` 形成低秩诊断统计，`project26.py`、`closure26.py` 与 `sweep26.cpp` 分析读出压缩及状态投影。`fixed26.py` 计算固定精度和幅度上限，`fixed26.cpp` 重放逐次舍入。`normal26.cpp` 用训练流构造权重矩阵，`origin26.py`、`palette26.py` 求解统一刻度和整数值集合。`dict26.cpp`、`palette26.cpp` 先重放展开表，`pack26.py` 紧凑编码，`core26.py` 生成原生实现。

`bvi26.py dev` 预检八条流，`audit26.py` 对比全部 25 条开发流。`seal26.py` 冻结后 `bvi26.py check` 复核 35 条流，`reviewb26.py` 汇总。`ctc26.py`、`proof26.py` 写出、核对和原生解码固定决策短窗，`rd26.py` 计算四点曲线。`clock26.py` 同核计时，`time26.py` 汇总。`layout26` 检查真实对象，`lift26.py` 检查每一通道的可达整数和。观察记录 `.obs` 与 `.words` 和原码流不随材料分发。未开始大规模视频编码。
'''
def package():
 base=pub25/'SIR-D6-25-materials.zip'
 assert sha(base)=='32c42ea12dd86717c63f1dd87a79c85d5d568fcff9f0141014e4ade8bfa8fd54'
 extra=[k for k in lab26.iterdir()if k.suffix in ('.py','.cpp','.hpp','.md','.inl')and not k.name.startswith(('kit','publish','maker'))]
 extra+=list(tb26.glob('*.csv'))+list(pub26.glob('*.json'))+list(pub26.glob('*.xlsx'))+list(pub26.glob('*.md'))
 for ext in ('*.i16','*.u16','*.f64','*.u8','*.gram','*.f32','*.bin','*.pulse'):extra+=list(work26.glob(ext))
 path=pub26/'SIR-D6-26-materials.zip';items={}
 with zipfile.ZipFile(base)as src,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as out:
  def emit(n,b):
   assert '..'not in n.split('/')and not n.startswith('/')and n not in items,n
   items[n]=hashlib.sha256(b).hexdigest();out.writestr(n,b)
  for n in src.namelist():
   if n!='SHA256SUMS':emit(n if n!='README.md'else 'BASE25.md',src.read(n))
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
 with tempfile.TemporaryDirectory(dir=work26)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join('path%d/lab'%i for i in range(26,5,-1))+':lab')
  host=p/'e10-q2/HHI'
  def run0(*cmd):
   print('RUN',str(cmd[0])[:33],flush=True)
   subprocess.run(['python3',*cmd],cwd=b,env=env,check=True)
  files=['lab/'+q for q in ('bank26.hpp','joined26.hpp','readout26.cpp','replay26.cpp','make26.py','audit26.py','bvi26.py')]+['work/dict.i16','work/palette.i16']+['work/'+v['model']+e for v in tab26('cards')for e in ('','.pulse')]
  for x in files:(b/'path26'/x).unlink()
  run0('path26/lab/restore26.py')
  for x in files:assert sha(b/'path26'/x)==sha(r26/x),x
  run0('path26/lab/verify26.py')
  run0('path26/lab/draft26.py');assert sha(b/'path26/release/SIR-D6-26.md')==sha(pub26/'SIR-D6-26.md')
  run0('path26/lab/book26.py')
  run0('-c','from twentysix import build26;[build26(n,["-w"]) for n in ("replay26","layout26")]')
  assert subprocess.check_output(['path26/work/layout26'],cwd=b,env=env)==(tb26/'layout.csv').read_bytes()
  run0('path21/lab/host21.py',host);run0('path21/lab/make21.py',host)
  run0('path21/lab/package21.py','gen');run0('path21/lab/package21.py',host)
  run0('path26/lab/make26.py',host)
  for q in tab26('cards'):
   f=q['name']+'/Read'+q['name'];assert sha(work26/f)==sha(b/'path26/work'/f),f
  print('verified',len(files),'restored files and 4 readers byte for byte')
if __name__=='__main__':check(package())
