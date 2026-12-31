from twentyfour import *
from pathlib import Path
import zipfile,hashlib,tempfile
readme=r'''# SIR-D6-24　直接方向、共同路径强度及赔率等价映射

阅读 `sir-d6/path24/release/SIR-D6-24.md` 和同目录工作簿。包含本轮程序、模型、初始统计与结果，也包含 D6-21 至 D6-23 复算链。前一轮说明见 BASE23.md。所有路径按原目录关系解压。没有视频、业务码流、逐事件原始轨迹、可执行文件、HHI 库或服务器脚本包。

## 从统计和源码复核

需要 Python 3、NumPy、GNU C++17、OpenMP、AVX2 和 BMI2。按实际实现使用小端整数。以下命令从解压根目录开始。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=path24/lab:path23/lab:path22/lab:path21/lab:path20/lab:path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
mkdir -p path24/work path24/logs
python3 path24/lab/restore24.py
python3 path24/lab/verify24.py
python3 path24/lab/draft24.py
python3 path24/lab/book24.py
python3 -c 'from twentyfour import build24; [build24(n,["-w"]) for n in ("replay24","packed24","arithmetic24","proof24")]'
path24/work/proof24
path24/work/arithmetic24
```

`restore24.py` 从两类曲率统计重建直接方向及共同强度，复算条件码字和四个模型。`verify24.py` 核对划分、原有程序、支持集消融、近似、开发和冻结分区记录、BD-rate 与时间。独立表格复算不能替代原始编解码验证。

## 在匹配的参考工程上重新链接

另需原有 NJ3-Q2 567 的 HHI 目录及对应预编译库，HHI24 指向这个 HHI 目录。第一次构建从原环境的主工程取得对应对象。编译工具、库与文件路径会改变程序指纹，D6_BUILD_PATH 可用于将新目录映射回原先的 sir-d6 编译根。使用已匹配的 HHI 时执行以下命令。

```bash
python3 path21/lab/host21.py "$HHI24"
python3 path21/lab/make21.py "$HHI24"
python3 path21/lab/package21.py gen
python3 path21/lab/package21.py "$HHI24"
python3 path24/lab/make24.py "$HHI24"
python3 path24/lab/unify24.py "$HHI24"
path24/work/ready/Axis24/ReadAxis24 -b "$AXIS24_BIN" --SEIDecodedPictureHash=1
```

R1 为初次实现，R2 共用 196 B 赔率表，两者对应同一算法及码流标识。原型包括 Axis24、Fold24、Band24、Joint24。运行时保持解压后的相对路径和模型完整，切换参考使用原始 Current、567 和 Pulse23 各自的程序。R1 与 R2 指纹分别见 `matrix24.json`、`readers.json` 以及 `tables/rom.csv`。R2 用于同批六点时间，不用诊断等价支路代替。

## 完整原始数据依赖

原位复跑还需原有 BVI 的 137 条历史短流、分区、已存事件顺序、节点与符号元数据、基础表地址、历史参考程序和 CTC 的 44 条冻结短流。不要覆盖先前的冻结目录。

1. 用 `build24` 编译同名 C++ 程序。`probe24` 检查中间行，`facts24 select train` 和 `planes24 select train` 逐流收集统计。`linear24.py`、`solve24.py`、`rank24.py`、`escort24.py`、`supply24.py` 从训练源建立模型，从开发源评价。两类统计已随包提供。
2. `code24.py`、`test24.py`、`pack24.py` 产生参数，`flat24 flat`、`flat24 addr`、`post24 post` 进行整数重放。`packed24` 检查物理布局和对旧中间行的独立性。
3. `bvi24.py dev` 预检，`seal24.py` 冻结，`bvi24.py check` 和 `review24.py` 核对 35 条历史流。`ctc24.py`、`rd24.py`、`proof24.py` 在已有实验环境处理冻结短窗。`result24.py` 和 `rate24.py` 给出直接比较。`united24.py` 核对 R2，`evidence24.py` 比较程序身份和只读存储，`clock24.py` 轮换计时，`time24.py` 汇总。真实测试依赖匹配设备和原始归档。
4. 数据表中的 id、mask 和方案编号由对应脚本和报告定义。D6-24 的整数测量、历史文件节省及最终短窗 BD-rate 不混合。无需启动正式全帧、服务器作业或 DQ8。
'''
def package():
 base=pub23/'SIR-D6-23-materials.zip'
 assert sha(base)=='4805cfe591248dd927d12d22a07bf78e3a9404f7756fcd706cf0fbbb8d950bbf'
 extra=[k for k in lab24.iterdir()if k.suffix in ('.py','.cpp','.hpp','.md','.inl')and not k.name.startswith(('kit','publish'))]
 extra+=list(tb24.glob('*.csv'))+list(pub24.glob('*.json'))+list(pub24.glob('*.xlsx'))+list(pub24.glob('*.md'))
 for ext in ('*.gram','*.plane','*.float','*.int','*.i16','*.bin','*.pulse'):extra+=list(work24.glob(ext))
 path=pub24/'SIR-D6-24-materials.zip';items={}
 with zipfile.ZipFile(base)as src,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as out:
  def emit(n,b):
   assert '..'not in n.split('/')and not n.startswith('/')and n not in items,n
   items[n]=hashlib.sha256(b).hexdigest();out.writestr(n,b)
  for n in src.namelist():
   if n!='SHA256SUMS':emit(n if n!='README.md'else 'BASE23.md',src.read(n))
  emit('README.md',readme.encode())
  for f in sorted(set(extra)):
   b=f.read_bytes();n=str(f.relative_to(p))
   if f.suffix in ('.py','.md','.cpp','.hpp','.csv','.inl','.json'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',b),f
   emit(n,b)
  out.writestr('SHA256SUMS',''.join(v+'  '+k+'\n'for k,v in items.items()))
 with path.open('rb')as f:os.fsync(f.fileno())
 print('saved',len(items),path.stat().st_size,sha(path),flush=True)
 return path
def check(path):
 with tempfile.TemporaryDirectory(dir=work24)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join('path%d/lab'%k for k in range(24,5,-1))+':lab')
  host=p/'e10-q2/HHI'
  def run0(*cmd):
   print('RUN',str(cmd[0])[:37],flush=True)
   subprocess.run(['python3',*cmd],cwd=b,env=env,check=True)
  # Only remove generated copies in the temporary restoration directory.
  files=['lab/'+q for q in ('link24.hpp','bank24.hpp','replay24.cpp','readout24.cpp','post24.hpp','post24.cpp','bvi24.py')]+['work/'+q for q in ('flat.int','carrier.i16','prior.float')]+['work/'+v['model']+end for v in tab24('cards')for end in ('','.pulse')]
  for x in files:(b/'path24'/x).unlink()
  run0('path24/lab/restore24.py')
  for x in files:assert sha(b/'path24'/x)==sha(r24/x),x
  run0('path24/lab/verify24.py')
  run0('path24/lab/draft24.py');assert sha(b/'path24/release/SIR-D6-24.md')==sha(pub24/'SIR-D6-24.md')
  run0('path24/lab/book24.py')
  run0('-c','from twentyfour import build24;[build24(n,["-w"]) for n in ("replay24","packed24","arithmetic24","proof24")]')
  for f in ('proof24','arithmetic24'):subprocess.run([f'path24/work/{f}'],cwd=b,env=env,check=True)
  for k in ('arithmetic','division'):assert sha(b/'path24/tables'/(k+'.csv'))==sha(tb24/(k+'.csv'))
  run0('path21/lab/host21.py',host);run0('path21/lab/make21.py',host)
  run0('path21/lab/package21.py','gen');run0('path21/lab/package21.py',host)
  run0('path24/lab/make24.py',host);run0('path24/lab/unify24.py',host)
  for q in tab24('cards'):
   for pre in ('','ready/'):
    f=pre+q['name']+'/Read'+q['name'];assert sha(work24/f)==sha(b/'path24/work'/f),f
  assert sha(tb24/'rom.csv')==sha(b/'path24/tables/rom.csv')
  print('verified',len(files),'recreated files and 8 readers byte for byte')
if __name__=='__main__':check(package())
