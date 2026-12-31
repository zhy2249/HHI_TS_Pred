from thirtythree import *
import tempfile,zipfile
readme=r'''# SIR-D6-33　Slim30、Byte30、Open30 保真简化

解压目录包含三版压紧模型与同语义原模型、三套原生读入代码、复算程序、复核记录和报告。先看 `sir-d6/path33/release/SIR-D6-33.md`。Small 仅区分实现，不是新比特流。原三套编码模型没有替换。没有在包中附测试视频、实际码流、重建数据、私有工程或编译产物。

## 复算

Python 3.10 及以上，Linux 小端 x86-64，保留目录布局。使用项目的 ts_results_ledger.py。可不依赖私有 HHI 和视频完成压紧地址、摘要、分量 BD-rate、逐 QP 替换、六点计时与效率核算。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1
python3 path33/lab/portable33.py
python3 path33/lab/paper33.py
```

## 构建与使用

需要匹配的 NJ3-Q2 HHI 研究宿主，已有 GCC C++17 和 SSE4.1 的 HHI build/vscode-r 库。将 HHI30 设为该工程根目录。独立构建脚本只在解压副本生成目标文件和应用，沿用宿主的编译和链接选项。程序在 sir-d6 目录启动。无参数默认构建全部三个，也可传模型名。若复现原二进制哈希，需相同宿主、路径、编译工具链并设 D6_BUILD_PATH 为原 sir-d6 路径以映射编译根。

```bash
python3 path33/lab/build_local33.py "$HHI30"
path33/work/Slim30_Small/ReadSlim30 -b "$SLIM30_STREAM" --SEIDecodedPictureHash=1
path33/work/Byte30_Small/ReadByte30 -b "$BYTE30_STREAM" --SEIDecodedPictureHash=1
path33/work/Open30_Small/ReadOpen30 -b "$OPEN30_STREAM" --SEIDecodedPictureHash=1
```

只接受各自 D6-30 模型的码流。Current 仍使用原应用，567 仍用原应用。固定路径写入器、训练及旧程序生成参见前序材料 SIR-D6-30-materials.zip，SHA-256 为 6c61727c0731bdc8399bc1a1395740e9955dc6109928a732b7f258effd5eee8d。原报告已附在 path30/release。原始码流和回放轨迹另行保留。

## 研发脚本

其余研究脚本供有 D6-30 完整研究副本与本地原始流、轨迹的环境使用，独立读入和无视频复算不需要该环境。使用既有 lab 路径并在副本上操作，避免覆盖正式记录。

```bash
export PYTHONPATH=$(printf 'path%s/lab:' $(seq 33 -1 6))lab
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p path33/logs
python3 -c 'from thirtythree import build33;build33("proof33")'
python3 path33/lab/proof33.py
```

build33、node33、compact33 依次生成各项实现。route_test33.cpp 跑全量分派对照。pilot33 做开发短流比较，freeze33 记录程序与源代码指纹。native33 的 verify 参数验证已有解码日志，clock verify 验证已完成的计时。observations33 为单独的读表诊断程序，使用四个原 BVI 点，不参加计时。按已有授权范围使用，不附服务器和全帧任务。

tables 内 source 对应旧 30 版五套曲线的筛选记录。native 是本轮冻结的三套新实现。timing 为本次预热与逐轮计时。time_points、time_summary、unit 对应分点、平均及综合性价比。bd、qp 为直接积分和单点替换。分量数据由既有重建复用。readout 的访问量与程序时间分列在 audit 和 layout 中。
'''
def files():
 retained=[f for f in lab33.iterdir()if f.suffix in ('.py','.cpp','.hpp')and not f.name.startswith(('kit','publish'))]
 retained+=[lab31/'thirtyone.py',lab32/'thirtytwo.py',lab21/'Contributions21.inl',work21/'Split21/Ctx.cpp',lab30/'key30.hpp',lab30/'wire30.hpp',lab30/'sum30.hpp',lab29/'merge29.hpp',lab28/'sse28.hpp',lab24/'mapped24.hpp',pub30/'SIR-D6-30.md',pub30/'frozen.json',r33/'logs/proof']
 retained+=list(tb33.glob('*.csv'))+list(pub33.glob('*.md'))+list(pub33.glob('*.json'))+list(pub33.glob('*.xlsx'))
 retained+=list((p/'e10-q2/ledger').glob('*.py'))
 for k in ['Slim30','Byte30','Open30']:
  retained+=[work33/(k+'.bin'),work30/(k+'.bin'),work30/k/'RouteVLC.cpp']
  retained+=[work33/(k+'_Small')/s for s in ('RouteBin.cpp','Syntax.cpp','Ratio28.h')]
 return retained
def pack():
 path=pub33/'SIR-D6-33-materials.zip';info={}
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  def emit(k,b):
   assert k not in info and not k.startswith('/') and '..'not in k.split('/')
   if Path(k).suffix not in ('.bin','.xlsx'):
    assert not re.search(rb'/home/|/mnt/|/tmp/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',b),k
   z.writestr(k,b);info[k]=hashlib.sha256(b).hexdigest()
  emit('README.md',readme.encode())
  for f in sorted(files()):emit(str(f.relative_to(p)),f.read_bytes())
  z.writestr('SHA256SUMS',''.join(h+'  '+k+'\n'for k,h in info.items()))
 with path.open('rb')as f:os.fsync(f.fileno())
 print('packaged',len(info),path.stat().st_size,sha(path),flush=True)
 return path
def check(path,build=True):
 with tempfile.TemporaryDirectory(dir=work33)as tmp:
  x=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(x)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],check=True,cwd=x)
  env=dict(os.environ,PYTHONPATH='',D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1')
  def run(*args):subprocess.run(['python3',*args],env=env,cwd=x/'sir-d6',check=True)
  run('path33/lab/portable33.py')
  run('path33/lab/paper33.py')
  assert sha(x/'sir-d6/path33/release/SIR-D6-33.md')==sha(pub33/'SIR-D6-33.md')
  if build:run('path33/lab/build_local33.py',p/'e10-q2/HHI')
  print('validated',build,flush=True)
if __name__=='__main__':check(pack(),'fast'not in sys.argv)
