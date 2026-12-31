from thirtyfour import *
import tempfile,zipfile
readme=r'''# SIR-D6-34　相对末非零位置与统一概率观测

从 `sir-d6/path34/release/SIR-D6-34.md` 和同目录工作簿开始。附原生读入实现、冻结模型、固定路径熵写入代码、训练研究脚本与逐点指标。三套模型均来自 BVI-DVC，编码器端保留已有语法决策，视频重编码及正式全帧计时不在本包内。未附私有 HHI、视频、码流、原始研究轨迹、构建产物和预编译程序。

## 无视频复算

Linux 小端 x86-64，Python 3.10。保留目录布局。从解压位置执行。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=path33/lab
python3 path34/lab/verify_local34.py
python3 path34/lab/paper34.py
python3 path34/lab/book34.py
```

复算地址映射、数值例子、独立验证分组、220 组四点 BD-rate、880 项 QP 贡献、计时和单位资源收益。原流重建 MD5 由已有记录核对，重新实测需另备源流和宿主。

## 三套独立原生解码器

使用匹配的 NJ3-Q2 HHI 研究宿主、已构建的 build/vscode-r 库和相同的工具开关。设置 HHI30 为该 HHI 工程根目录。C++17，原生程序沿用 GCC SSE4.1 选项。用原编译器、同一宿主路径及库，设置 D6_BUILD_PATH 为原 sir-d6 研究目录可严格复核二进制哈希。其它环境只核对模型、逐事件结果及重建。未设置 D6_BUILD_PATH 时仅列出应用摘要。

```bash
python3 path34/lab/build_local34.py "$HHI30"
path34/work/Radius34/ReadRadius34 -b "$RADIUS_STREAM" --SEIDecodedPictureHash=1
path34/work/Offset34/ReadOffset34 -b "$OFFSET_STREAM" --SEIDecodedPictureHash=1
path34/work/Refit34/ReadRefit34 -b "$REFIT_STREAM" --SEIDecodedPictureHash=1
```

各程序从 sir-d6 下读取 path34/work 的同名压紧模型。Refit34 0xD751、Radius34 0xD752、Offset34 0xD753。Current、567 和 Slim30 继续使用各自程序。请勿互换相同字节长度的不同模型。重训模型需新标识并同步冻结读写两端。

## 完整研究副本中的训练与测试

以下研发操作需要本地已有的原始轨迹、前序代码与相应训练分区。脱离这些数据仅运行上述无视频复算。原 D6-30 训练包 SHA-256 为 6c61727c0731bdc8399bc1a1395740e9955dc6109928a732b7f258effd5eee8d，D6-33 复现包为 9df32d0e3b0e222b44c84d6b1ebfeffe263b60bceb961d6ce476b169ce8211b2。

在与冻结件隔离的新副本使用既有 HHI 和同一批 BVI-DVC 历史轨迹，保持 path34 的输入与模型文件名。需要 NumPy、AVX2、OpenMP，训练使用两个线程。

```bash
export PYTHONPATH=$(printf 'path%s/lab:' $(seq 34 -1 6))lab
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p path34/work path34/tables path34/logs path34/release
python3 path34/lab/create34.py
python3 path34/lab/orbitpack34.py gen
python3 -c 'from thirtyfour import build34; [build34(n,["-w"]) for n in ("retrain34","orbitcheck34")]'
path34/work/retrain34 0 1 8 3 2 4 5 6 7
python3 path34/lab/orbitpack34.py
python3 path34/lab/rank34.py
python3 path34/lab/build34.py "$HHI30"
```

训练只读取 77 条拟合流。诊断分解从 gap34、scope34、project34、joint34、solve34、share34 和 hold34 开始。marginal34 与 screen34 处理交叉验证，contrast34 复核原地址内的方向差异。bvi 的写入及解码入口为 check34，冻结为 lock34，四点诊断计时为 speed34。panel34 读取冻结版本的旧 44 点 CTC 轨迹，clock34 测固定六点。正式测量应用和训练用浮点库分离，脚本不包含服务器提交。verify34 用于完整研究环境复核原始输入、源码和日志，verify_local34 用于本包复算。

压紧模型见 path34/work 中的三份同名 .bin。每个程序目录中，Basis34.h 为概率读出逻辑，RouteVLC.cpp 负责身份校验，RouteBin.cpp 为算术及状态路径。工作簿中开发对照和 BVI 收益按节省为正表示，短窗 BD-rate 以负数为节省。
'''
def files():
 retained=[f for f in lab34.iterdir()if f.suffix in ('.py','.cpp','.hpp')and not f.name.startswith(('kit','publish'))]
 retained+=[lab31/'thirtyone.py',lab32/'thirtytwo.py',lab21/'Contributions21.inl',work21/'Split21/Ctx.cpp',lab30/'key30.hpp',lab30/'wire30.hpp',lab30/'sum30.hpp',lab29/'merge29.hpp',lab28/'sse28.hpp',lab24/'mapped24.hpp',pub33/'SIR-D6-33.md',pub33/'frozen.json',work33/'Slim30_Small/Syntax.cpp',work30/'Slim30.bin',work30/'G2r3m15e6.f32']
 retained+=[lab33/f for f in ['portable33.py','paper33.py','route33.hpp','compact33.hpp','thirtythree.py','build33.py','packednode33.hpp','pilot33.py']]
 retained+=list(tb34.glob('*.csv'))+list(pub34.glob('*.md'))+list(pub34.glob('*.json'))+list(pub34.glob('*.xlsx'))
 retained+=list((p/'e10-q2/ledger').glob('*.py'))
 retained+=list(work34.glob('*.bin'))+list(work34.glob('*.f32'))+[work34/'code.i8']
 for k in ['Refit34','Radius34','Offset34']:
  retained+=[work34/k/s for s in ('RouteBin.cpp','RouteVLC.cpp','Basis34.h','Ratio28.h')]
 return retained
def pack():
 path=pub34/'SIR-D6-34-materials.zip';info={}
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  def emit(k,b):
   assert k not in info and not k.startswith('/') and '..'not in k.split('/')
   if Path(k).suffix not in ('.bin','.xlsx','.f32','.i8'):
    assert not re.search(rb'/home/|/mnt/|/tmp/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',b),k
   z.writestr(k,b);info[k]=hashlib.sha256(b).hexdigest()
  emit('README.md',readme.encode())
  for f in sorted(files()):emit(str(f.relative_to(p)),f.read_bytes())
  z.writestr('SHA256SUMS',''.join(h+'  '+k+'\n'for k,h in info.items()))
 with path.open('rb')as f:os.fsync(f.fileno())
 print('packaged',len(info),path.stat().st_size,sha(path),flush=True)
 return path
def check(path,build=True):
 with tempfile.TemporaryDirectory(dir=work34)as tmp:
  x=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(x)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],check=True,cwd=x)
  env=dict(os.environ,PYTHONPATH='path33/lab',D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1')
  def run(*args):subprocess.run(['python3',*args],env=env,cwd=x/'sir-d6',check=True)
  run('path34/lab/verify_local34.py')
  run('path34/lab/paper34.py')
  assert sha(x/'sir-d6/path34/release/SIR-D6-34.md')==sha(pub34/'SIR-D6-34.md')
  if build:run('path34/lab/build_local34.py',p/'e10-q2/HHI')
  print('validated',build,flush=True)
if __name__=='__main__':check(pack(),'fast'not in sys.argv)
