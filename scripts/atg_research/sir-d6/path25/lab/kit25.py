from twentyfive import *
import zipfile,tempfile,hashlib
readme=r'''# SIR-D6-25　系数幅值路径的共用预测和末端反馈

从 `sir-d6/path25/release/SIR-D6-25.md` 和同目录工作簿开始。上轮材料说明见 `BASE24.md`。权值从 BVI-DVC 统计复算，读写程序在原 567 配套 HHI 环境构建。这里只含研究原型、恢复代码、汇总统计、示例、模型和报告。未收入视频、业务码流、完整逐事件轨迹、HHI 私有库或正式编码作业。

## 独立复算

环境为 GNU C++17、AVX2、OpenMP、小端整数、Python 3.10 和 NumPy。先在解压根目录执行以下命令。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=path25/lab:path24/lab:path23/lab:path22/lab:path21/lab:path20/lab:path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
mkdir -p path25/work path25/logs
python3 path25/lab/restore25.py
python3 path25/lab/verify25.py
python3 path25/lab/draft25.py
python3 path25/lab/book25.py
python3 -c 'from twentyfive import build25; build25("replay25",["-w"]); build25("example25",["-w"])'
```

`restore25.py` 从 `.stem` 和 `.moment` 二阶统计量恢复两个整数参数池，再生成实际四个程序使用的紧凑包。`verify25.py` 按项目函数重算四点曲线及逐 QP 替换，核对拟合、消融、重建记录、耗时、资源和冻结指纹。独立复算能重建参数及表格。原始重建哈希和性能计时的重新测量依赖原始输入。

## 配套 HHI 参考工程

需要 NJ3-Q2 的 567 版本 HHI 源码、对应预编译库、编译选项和 CMake 输出，HHI25 是该 HHI 目录。应用程序指纹还取决于编译器与绝对路径。D6_BUILD_PATH 可用于将当前 sir-d6 目录映射回原始构建位置。

```bash
python3 path21/lab/host21.py "$HHI25"
python3 path21/lab/make21.py "$HHI25"
python3 path21/lab/package21.py gen
python3 path21/lab/package21.py "$HHI25"
python3 path25/lab/make25.py "$HHI25"
path25/work/Path25/ReadPath25 -b "$PATH25_BIN" --SEIDecodedPictureHash=1
```

原型按相对路径读取已冻结的模型。PATH25_BIN 必须携带 0xD6C4。其它三个对应 0xD6C1 至 0xD6C3。不得混读，恢复基线时用原始 Current 程序与原始流。`matrix25.json` 中 Joint24 为旧码流归档对应的 R1，`sections.csv` 和 `times.csv` 记录同码流 R2 的实际计时程序。

## 依赖历史轨迹的步骤

各阶段输入沿用上一轮目录，另需原 BVI-DVC 轨迹、去标识的原码流和 44 条固定窗口轨迹。`roles25.cpp`、`cut25.cpp` 做信息分解，`chart25.cpp` 检查地址与首项替代。`stem25.cpp` 根据训练和开发流提取充分统计。`code25.py` 拟合主模型，`train25.cpp` 生成按路径的反馈统计，`adaptive25.py` 求整数增益，`close25.cpp` 走全状态开发重放。`solo25.cpp`、`cov25.cpp`、`geom25.cpp` 为早期替代方向，未附占用较大的分类试验全矩阵。`example25.cpp` 和 `audit25.py` 核对标量及快速实现。`bvi25.py dev` 进行八点原生预检，`seal25.py` 冻结后 `bvi25.py check` 复核 35 条流。`ctc25.py` 使用冻结程序执行固定决策码流重放与原生解码，`proof25.py` 检查一致性和错配，`rd25.py` 计算 BD-rate，`clock25.py` 执行同核计时，`time25.py` 汇总。冻结表格与源码不能替代原视频上的全流程编码测试。没有全帧、服务器或 DQ8 提交入口。
'''
def package():
 base=pub24/'SIR-D6-24-materials.zip'
 assert sha(base)=='74ea0dc17947909af7e6ad8a534e6661c61da5ecd2f3f3e3161ae02c9196f466'
 extra=[k for k in lab25.iterdir()if k.suffix in ('.py','.cpp','.hpp','.md','.inl')and not k.name.startswith(('kit','publish'))]
 extra+=list(tb25.glob('*.csv'))+list(pub25.glob('*.json'))+list(pub25.glob('*.xlsx'))+list(pub25.glob('*.md'))
 extra+=[work25/'Stage25Bin.cpp']
 for ext in ('*.stem','*.moment','*.geo','*.i16','*.bin','*.coeff','*.solo'):extra+=list(work25.glob(ext))
 path=pub25/'SIR-D6-25-materials.zip';items={}
 with zipfile.ZipFile(base)as src,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as out:
  def emit(n,b):
   assert '..'not in n.split('/')and not n.startswith('/')and n not in items,n
   items[n]=hashlib.sha256(b).hexdigest();out.writestr(n,b)
  for n in src.namelist():
   if n!='SHA256SUMS':emit(n if n!='README.md'else 'BASE24.md',src.read(n))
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
 with tempfile.TemporaryDirectory(dir=work25)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join('path%d/lab'%i for i in range(25,5,-1))+':lab')
  host=p/'e10-q2/HHI'
  def run0(*cmd):
   print('RUN',str(cmd[0])[:33],flush=True)
   subprocess.run(['python3',*cmd],cwd=b,env=env,check=True)
  files=['lab/'+q for q in ('readout25.cpp','replay25.cpp','bvi25.py')]+['work/'+q for q in ('Stage25Bin.cpp','pool.i16','motion.i16')]+['work/'+v['model']for v in tab25('cards')]
  for x in files:(b/'path25'/x).unlink()
  run0('path25/lab/restore25.py')
  for x in files:assert sha(b/'path25'/x)==sha(r25/x),x
  run0('path25/lab/verify25.py')
  run0('path25/lab/draft25.py');assert sha(b/'path25/release/SIR-D6-25.md')==sha(pub25/'SIR-D6-25.md')
  run0('path25/lab/book25.py')
  run0('-c','from twentyfive import build25;[build25(n,["-w"]) for n in ("replay25","example25")]')
  run0('path21/lab/host21.py',host);run0('path21/lab/make21.py',host)
  run0('path21/lab/package21.py','gen');run0('path21/lab/package21.py',host)
  run0('path25/lab/make25.py',host)
  for q in tab25('cards'):
   f=q['name']+'/Read'+q['name'];assert sha(work25/f)==sha(b/'path25/work'/f),f
  print('verified',len(files),'restored files and 4 readers byte for byte')
if __name__=='__main__':check(package())
