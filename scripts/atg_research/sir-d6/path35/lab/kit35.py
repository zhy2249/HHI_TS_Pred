from thirtyfive import *
import zipfile,tempfile
readme=r'''# SIR-D6-35　联合校准与幅值路径

先阅读 `sir-d6/path35/release/SIR-D6-35.md` 和同目录工作簿。独立复算和编译步骤如下。包内包含原生解码器接入代码、部署模型、训练与定点写入研究脚本、统计表及复核记录。未附原始视频、测试流、原始训练轨迹、编译产物或 HHI 私有工程。

## 无视频复算

Linux 小端 x86-64，Python 3.10 或以上，保持解压后的目录结构。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=path33/lab
python3 path35/lab/local35.py
PYTHONPATH=path35/lab:path33/lab python3 -c 'from audit35 import audit35;from both35 import compare;from units35 import pilot,modelinfo;from limits35 import bound35;audit35();compare();pilot();modelinfo(False);bound35()'
python3 path35/lab/paper35.py
python3 path35/lab/book35.py
g++ -O3 -std=c++17 -msse4.1 path35/lab/integer35.cpp -o path35/work/integer35
path35/work/integer35
```

复算模型对应关系、投影展开、七级算例、直接积分、逐点替换、两批计时和逐组费用。原生 MD5 已在原环境运行验证，独立重跑需要对应的测试码流。

## 构建和使用独立应用

使用同版本 NJ3-Q2 HHI 工程及已构建的 build/vscode-r 库。HHI30 指向该项目根目录。保留宿主配置，GCC C++17、SSE4.1。设置 D6_BUILD_PATH 为原研究目录 sir-d6 的绝对路径可在相同宿主、编译器和库的条件下验证二进制哈希。异构环境可能无法逐字节复现程序，应以模型和解码结果复核。

```bash
python3 path35/lab/build_local35.py "$HHI30"
path35/work/Pool35/ReadPool35 -b "$POOL35_STREAM" --SEIDecodedPictureHash=1
path35/work/End35/ReadEnd35 -b "$END35_STREAM" --SEIDecodedPictureHash=1
path35/work/Front/ReadFront -b "$LINE35_STREAM" --SEIDecodedPictureHash=1
```

三个程序在 sir-d6 目录运行。Pool35、End35、Line35 的实验标识依次为 0xD761、0xD762、0xD763。Line35 在开发区确定采用 Front 布局，模型和标识始终为 Line35。它的入口在 Front/RouteBin.cpp，身份校验在 Line35/RouteVLC.cpp。原始 Current、567 和 Radius34 单独保留。各程序只读取自己的压紧模型，未将七级验证用展开系数表部署到解码器。

## 完整研究环境

训练、事件收集和算术重放需要完整已有研究副本及原有 BVI-DVC 数据。宿主与上轮关系见 path34/release 报告，上轮复现包的 SHA-256 为 fda046fb6be00b1a348d8164cbab621c7155f7a2ee3c3e2f8f33d1cf3e1ab3af。只在新的独立副本上运行研究脚本，保留冻结模型、日志和测试点清单。

```bash
export PYTHONPATH=$(printf 'path%s/lab:' $(seq 35 -1 6))lab
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p path35/logs path35/tables path35/work
python3 path35/lab/emit35.py
python3 path35/lab/pack35.py emit
python3 -c 'from thirtyfive import build35;[build35(k,["-w"]) for k in ("train35","score35","assay35")]'
path35/work/train35 $(seq 0 17)
python3 path35/lab/pack35.py
python3 path35/lab/result35.py
```

主模型只需要 P16，完整对照使用全部 18 组。训练采用同一批 77 条非 CTC 数据，OpenMP 两线程。路径误差分组见 sum35、grad35。moment35 生成二阶矩，law35、basis35 求解并打包，chain35、more35 验证逐事件载荷。build35 生成独立应用，variant35、compact35 比较同语义实现。speed35 和 flat35 只用于开发计时。lock35 冻结，held35 复核，panel35 只读回放旧短流。clock35、back35 为双向轮换计时。verify35 需完整本地副本。请保留已冻结的身份和原始测试范围。没有正式服务器或全帧提交入口。
'''
def files():
 keep=[f for f in lab35.iterdir()if f.suffix in ('.py','.hpp','.cpp')and not f.name.startswith(('kit','publish'))]
 keep+=[lab31/'thirtyone.py',lab32/'thirtytwo.py',lab21/'Contributions21.inl',work21/'Split21/Ctx.cpp',lab30/'key30.hpp',lab30/'wire30.hpp',lab30/'sum30.hpp',lab29/'merge29.hpp',lab28/'sse28.hpp',lab24/'mapped24.hpp',pub34/'SIR-D6-34.md',pub34/'frozen.json',work33/'Slim30_Small/Syntax.cpp',work34/'R2p0.bin',work34/'R2p0.f32']
 keep+=[lab33/k for k in ['portable33.py','paper33.py','route33.hpp','compact33.hpp','thirtythree.py','build33.py','pilot33.py']]
 keep+=[lab34/k for k in ['thirtyfour.py','reader34.hpp','add34.hpp','orbit34.hpp','orbitpack34.py','build34.py','retrain34.cpp','train34.hpp','write34.cpp','panel34.cpp']]
 keep+=list(tb35.glob('*.csv'))+list(pub35.glob('*.md'))+list(pub35.glob('*.json'))+list(pub35.glob('*.xlsx'))
 keep+=list((p/'e10-q2/ledger').glob('*.py'))
 keep+=[f for f in work35.iterdir()if f.is_file()and f.suffix in ('.bin','.f32','.g','.i16')]
 for n in ['Pool35','End35','Line35','Front']:
  keep+=[work35/n/z for z in ['RouteBin.cpp','Basis35.h','Ratio28.h']]
  if n!='Front':keep.append(work35/n/'RouteVLC.cpp')
 return keep
def pack():
 path=pub35/'SIR-D6-35-materials.zip';info={}
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  def emit(k,b):
   assert k not in info and not k.startswith('/') and '..'not in k.split('/')
   if Path(k).suffix not in ('.bin','.xlsx','.f32','.i8','.i16','.g'):
    assert not re.search(rb'/home/|/mnt/|/tmp/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',b),k
   z.writestr(k,b);info[k]=hashlib.sha256(b).hexdigest()
  emit('README.md',readme.encode())
  for f in sorted(files()):emit(str(f.relative_to(p)),f.read_bytes())
  z.writestr('SHA256SUMS',''.join(h+'  '+k+'\n'for k,h in info.items()))
 with path.open('rb')as f:os.fsync(f.fileno())
 print('packaged',len(info),path.stat().st_size,sha(path),flush=True)
 return path
def check(path,build=True):
 with tempfile.TemporaryDirectory(dir=work35)as tmp:
  x=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(x)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],check=True,cwd=x)
  env=dict(os.environ,PYTHONPATH='path33/lab',D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1')
  def run(*args):subprocess.run(['python3',*args],env=env,cwd=x/'sir-d6',check=True)
  run('path35/lab/local35.py')
  run('-c','import sys;sys.path.insert(0,"path35/lab");from audit35 import audit35;from both35 import compare;from units35 import pilot,modelinfo;from limits35 import bound35;audit35();compare();pilot();modelinfo(False);bound35()')
  run('path35/lab/paper35.py')
  run('path35/lab/book35.py')
  subtree=x/'sir-d6'
  subprocess.run(['g++','-O3','-std=c++17','-msse4.1','path35/lab/integer35.cpp','-o','path35/work/integer35'],cwd=subtree,env=env,check=True)
  assert subprocess.check_output(['path35/work/integer35'],cwd=subtree,text=True).strip()=='88014835 1499197'
  assert sha(x/'sir-d6/path35/release/SIR-D6-35.md')==sha(pub35/'SIR-D6-35.md')
  if build:run('path35/lab/build_local35.py',p/'e10-q2/HHI')
  print('validated',build,flush=True)
if __name__=='__main__':check(pack(),'fast'not in sys.argv)
