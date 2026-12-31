from twentyeight import *
from pathlib import Path
import zipfile,tempfile,hashlib
readme=r'''# SIR-D6-28　直接概率和单次仿射状态更新

先看 `sir-d6/path28/release/SIR-D6-28.md` 和同目录工作簿。本包提供四个冻结模型、整数算术读写原型、原生解码接入、训练程序、被冻结的离线检查点及复算资料。包含必要的前期研究依赖，不含视频、测试码流、逐事件训练轨迹、已链接程序或 HHI 私有库。

## 不需视频的复算

Linux、小端 x86-64、GNU C++17、OpenMP、NumPy 2.2.6、Python 3.10。原生 R2 用 HHI 原 DecoderLib 的 SSE4.1 选项。训练、重放和 R1 对照用 AVX2。命令从解压根目录开始。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=path28/lab:path27/lab:path26/lab:path25/lab:path24/lab:path23/lab:path22/lab:path21/lab:path20/lab:path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
mkdir -p path28/work path28/logs
python3 path28/lab/restore28.py
python3 path28/lab/verify28.py
python3 path28/lab/draft28.py
python3 path28/lab/book28.py
python3 -c 'from twentyeight import build28; [build28(n,["-w"]) for n in ("replay28","proofmath28","dyn28","retune28")]'
```

复算从轨迹汇总矩阵及训练后的检查点出发。重新生成聚类、整数表、读出与更新代码、四个紧凑模型，核对冻结指纹、预检、分量、四点积分、时间和额外时间指标。统计量不能替代从原始数据重训，也不能重新测量解码耗时。`Raw28` 是单独的 BVI 开发诊断，不能用于替代正式的 R2 对照。

## 匹配的参考工程

原生构建需 567 所用 NJ3-Q2 HHI 工程、编译配置与匹配的预编译库。设置 HHI28 指向该 HHI 目录。D6_BUILD_PATH 可用于将解压后的 sir-d6 根映射回原编译根。核对编译器、路径和库版本后才比较程序哈希。

```bash
python3 path28/lab/host28.py "$HHI28"
python3 path28/lab/pack28.py "$HHI28"
python3 path28/lab/stock28.py "$HHI28"
python3 path28/lab/inspect28.py "$HHI28"
path28/work/same/Lite28/ReadLite28 -b "$LITE28_BIN" --SEIDecodedPictureHash=1
```

Fork28、Wide28、Line28、Lite28 分别对应 0xD6F1、0xD6F2、0xD6F3、0xD6F4。LITE28_BIN 必须有相应的标识。R1 和 R2 的码流语义相同。正式程序是 `work/same` 下的 R2，按相对路径只读对应的参数文件。恢复基线使用未改的 Current 和原流。工程接入仅在独立副本生成替换对象，未对编码器模式搜索、量化或滤波作修改。为保持原库 ABI，原型用工作线程局部状态，仅验证单个活跃子流的参考软件路径。

## 依赖原始资料的流程

下列每个 C++ 原型都可用 `twentyeight.build28(name,["-w"])` 单独构建。执行需要与研究主机一致的轨迹、片源划分及旧表，不能从 CTC 曲线反推权值。

1. `latent28` → `evolve28.py` → `mom28` → `direct28.py` 产生仿射初值与直接读出。`pilot28` 和 `eval28.py` 核验初步模型。
2. `dyn28 0 1 2` 用训练流标签与教师行学习。`round28.py` 导出量化诊断，`quant28 round` 后用 `round28.py round` 汇总。
3. `reach28` → `group28.py` → `makelearn28.py` 生成分组及受限初值。将 `makelearn28.py` 打印的名称逐个作为 `retune28` 的参数。`tally28.py` → `quant28 share` → `round28.py share` 验证所有配置。
4. `pack28.py`、`stock28.py`、`transport28.py` 产生紧凑实现。`bvi28.py dev`、`audit28.py` 和 `same28.py` 验证八流预检和 25 条开发流。`seal28.py` 固定四版，`bvi28.py check` 复核 35 条历史流。`proofmath28` 对照标量及真实开发流样本。
5. `ctc28.py` 按相同的 44 个短窗执行，`proof28.py` 核对逐帧哈希和错配。`rd28.py` 调用项目 BD-rate 模块。`clock28.py` 每点七个程序同核轮换，`time28.py` 和 `effect28.py` 计算时间和单位开销。没有新的全帧、服务器或 DQ8 启动程序。
'''
def package():
 base=pub27/'SIR-D6-27-materials.zip'
 assert sha(base)=='cfd97c07dd51671e14932fa28efb9e81f7d937ff2ea215a61d36c61c5c2d3150'
 extra=[k for k in lab28.iterdir()if k.suffix in ('.py','.cpp','.hpp','.md','.inl')and not k.name.startswith(('kit','publish','maker'))]
 extra+=list(tb28.glob('*.csv'))+list(pub28.glob('*.json'))+list(pub28.glob('*.xlsx'))+list(pub28.glob('*.md'))
 for ext in ('*.i16','*.obs','*.state','*.bin','*.metric','*.start','*.nn','*.npz'):extra+=list(work28.glob(ext))
 extra=[k for k in extra if k.name!='first.bin']+[work21/'Split21/Ctx.cpp']
 for q in tab28('cards'):
  folder=work28/'same'/q['name']
  extra.extend(folder/f for f in ('RouteBin.cpp','RouteVLC.cpp','Ratio28.h'))
 path=pub28/'SIR-D6-28-materials.zip';items={}
 with zipfile.ZipFile(base)as src,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as out:
  def emit(n,b):
   assert '..'not in n.split('/')and not n.startswith('/')and n not in items,n
   items[n]=hashlib.sha256(b).hexdigest();out.writestr(n,b)
  for n in src.namelist():
   if n in ('SHA256SUMS','README.md')or n.startswith('BASE')or Path(n).suffix in ('.gram','.f64','.moment','.dyn','.geo','.npz','.xlsx','.plane','.obs','.solo','.i16','.f32','.mom','.coeff','.md')and n!='sir-d6/SIR-D6-v3.md':continue
   emit(n,src.read(n))
  emit('README.md',readme.encode())
  for f in sorted(set(extra)):
   b=f.read_bytes();n=str(f.relative_to(p))
   if f.suffix in ('.py','.md','.cpp','.hpp','.csv','.inl','.json'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',b),f
   emit(n,b)
  assert all(items['sir-d6/'+k]==v for k,v in json.loads((pub28/'frozen.json').read_text())['files'].items())
  out.writestr('SHA256SUMS',''.join(v+'  '+k+'\n'for k,v in items.items()))
 with path.open('rb')as h:os.fsync(h.fileno())
 print('saved',len(items),path.stat().st_size,sha(path),flush=True)
 return path
def check(path):
 with tempfile.TemporaryDirectory(dir=work28)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join('path%d/lab'%i for i in range(28,5,-1))+':lab')
  host=p/'e10-q2/HHI'
  def run0(*cmd):
   print('RUN',str(cmd[0])[:54],flush=True)
   subprocess.run(['python3',*cmd],cwd=b,env=env,check=True)
  files=['lab/'+q for q in ('sse28.hpp','cost28.hpp','retune28.cpp','replay28.cpp','audit28.py','bvi28.py')]+['work/'+q for q in ('evolution.i16','heads.i16','seed.npz','round.i16','share.i16')]+['work/'+v['model']for v in tab28('cards')]
  for x in files:(b/'path28'/x).unlink()
  run0('path28/lab/restore28.py')
  for x in files:assert sha(b/'path28'/x)==sha(r28/x),x
  run0('path28/lab/verify28.py')
  run0('path28/lab/draft28.py');assert sha(b/'path28/release/SIR-D6-28.md')==sha(pub28/'SIR-D6-28.md')
  run0('path28/lab/book28.py')
  run0('-c','from twentyeight import build28;[build28(n,["-w"]) for n in ("replay28","proofmath28","dyn28","retune28")]')
  run0('path28/lab/host28.py',host)
  run0('path28/lab/pack28.py',host)
  run0('path28/lab/stock28.py',host)
  run0('path28/lab/inspect28.py',host)
  assert sha(b/'path28/tables/stock.csv')==sha(tb28/'stock.csv')
  for q in tab28('cards'):
   for v in ('','same/'):
    f=v+q['name']+'/Read'+q['name'];assert sha(work28/f)==sha(b/'path28/work'/f),f
  print('verified',len(files),'regenerated files and 8 readers byte for byte')
if __name__=='__main__':check(package())
