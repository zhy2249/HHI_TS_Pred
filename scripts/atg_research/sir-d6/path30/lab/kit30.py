from thirty import *
import zipfile,tempfile
help30=r'''# SIR-D6-30　历史状态与当前观测的联合读出

先看 `sir-d6/path30/release/SIR-D6-30.md` 和同目录工作簿。本包包括三版冻结模型、解码器和整数写入器的生成程序、离线训练及统计、测试摘要与前序构建依赖。未附原始视频、测试码流、逐事件训练轨迹、HHI 私有工程、预链接目标或二进制程序。写入器用于复用参考决策及验证熵编解码一致性，不会重新搜索视频编码模式。

## 无视频复算

Linux 小端 x86-64、Python 3.10、NumPy 2.2.6、GNU C++17 和 OpenMP。从解压目录开始，保留父目录相对布局。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=$(printf 'path%s/lab:' $(seq 30 -1 6))lab
mkdir -p path30/logs
python3 path30/lab/restore30.py
python3 path30/lab/verify30.py
python3 path30/lab/paper30.py
python3 path30/lab/book30.py
```

可由本包中的二阶矩、浮点模型、逐点及逐轮数据复算条件消元、开发增量、权值打包、模型哈希、数值实例、分量积分、帧段开销及解码时间统计。完整重放需要原始轨迹和对应源流。

## 独立原生程序

使用项目既有 NJ3-Q2 参考工程及其已构建的 HHI 库。HHI30 指向该工程根目录。原生应用按同一工程的 SSE4.1 配置，训练和重放使用本机 AVX2。需要严格复现二进制哈希时，使用相同编译器和库、相同工程路径，并把 D6_BUILD_PATH 设为原构建的 sir-d6 的绝对路径以映射编译根。若路径不同，先验证模型和码流等价性。

```bash
python3 path28/lab/host28.py "$HHI30"
python3 path30/lab/pack30.py "$HHI30"
path30/work/Slim30/ReadSlim30 -b "$SLIM30_STREAM" --SEIDecodedPictureHash=1
```

运行时从 sir-d6 目录读取 path30/work 里已生成的同名模型。每程序仅接受自己的标识。原始 Current 使用原程序。模型识别和集成在 RouteVLC.cpp、RouteBin.cpp，数值内核为 wire30.hpp、sum30.hpp 和 key30.hpp。

## 在具备原始研究轨迹的副本复算拟合与整数检查

使用 19 源 77 流拟合、4 源 25 流开发。第二步的字节压缩根据训练模型生成。本地实测两个 CPU 线程。只在单独工作副本运行，保留冻结原件。

```bash
python3 -c 'from thirty import build30; [build30(k,["-w"]) for k in ("train30","fit30","retrain30","score30","flexscore30","integer30","instance30")]'
path30/work/train30 residual local free base small common
path30/work/score30 early M255d{0,1,2}e6 M0d0e6 M15d1e6 M240d1e6
python3 path30/lab/early30.py early
path30/work/fit30 G{0,2,1,3}r3m255 G2r0m255 G0r{1,2}m255 G2r3m15 G2r3m240 G2r3m1023
path30/work/flexscore30 flex 64 G{0,2,1,3}r3m255e6 G2r0m255e6 G0r{1,2}m255e6 G2r3m{15,240}e6
path30/work/flexscore30 high 128 G2r3m{255,1023}e6
python3 path30/lab/transfer30.py
path30/work/retrain30 G2r3m255q{8,4,64} G2r3m15q{8,64} G{0,1,3}r3m255q8
path30/work/flexscore30 qat 64 G2r3m255e6q{4,8}e{0,4} G2r3m255e6q64e4 G2r3m15e6q{8,64}e4 G{0,1,3}r3m255e6q8e4
for name in flex high qat
do
  python3 path30/lab/review30.py "$name"
done
python3 path30/lab/pack30.py "$HHI30"
python3 path30/lab/integrity30.py
path30/work/instance30
```

开发流和冻结后的 35 条历史 BVI 流验证见 bvi30.py。原生窗口复核脚本为 ctc30.py、proof30.py。计时程序 clock30.py 的 verify 参数只校验现有完整日志，重测应在空的测量目录完成。前期实验的独立核验要求见对应 README。未附全帧或服务器批量提交任务。
'''
def pack():
 old=pub29/'SIR-D6-29-materials.zip'
 assert sha(old)=='de6cb93ad9bcecb1ad10e79a53fcd2309d2d40ca79f1cbd25cb2bcb532ae4e8f'
 out=pub30/'SIR-D6-30-materials.zip';info={}
 retained=[v for v in lab30.iterdir()if v.suffix in ('.py','.cpp','.hpp')and not v.name.startswith(('kit','publish'))]
 retained+=list(tb30.glob('*.csv'))+list(pub30.glob('*.md'))+list(pub30.glob('*.json'))+list(pub30.glob('*.xlsx'))
 retained+=[v for v in work30.iterdir()if v.is_file()and v.suffix in ('.bin','.act','.real','.values','.model','.f32','.f64','.i8','.txt','.grid','.i32')and v.name!='allow']
 for x in tab30('cards'):retained+=[work30/x['name']/k for k in ('Ratio28.h','RouteBin.cpp','RouteVLC.cpp')]
 with zipfile.ZipFile(old)as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as new:
  def emit(k,raw):
   assert k not in info and not k.startswith('/')and '..'not in k.split('/')
   new.writestr(k,raw);info[k]=hashlib.sha256(raw).hexdigest()
  for key in z.namelist():
   if key=='SHA256SUMS':continue
   emit(key if key!='README.md'else 'README29.md',z.read(key))
  emit('README.md',help30.encode())
  for f in sorted(retained):
   b=f.read_bytes();k='sir-d6/'+str(f.relative_to(root))
   if f.suffix in ('.py','.cpp','.hpp','.csv','.md','.txt','.json'):
    assert not re.search(rb'/home/|/mnt/|/tmp/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',b),k
   emit(k,b)
  new.writestr('SHA256SUMS',''.join(h+'  '+k+'\n'for k,h in info.items()))
 with out.open('rb')as f:os.fsync(f.fileno())
 print('packaged',len(info),'entries',out.stat().st_size,sha(out),flush=True)
 return out
def check(path):
 with tempfile.TemporaryDirectory(dir=work30)as folder:
  x=Path(folder)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(x)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],check=True,cwd=x)
  env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join(f'path{q}/lab'for q in range(30,5,-1))+':lab')
  cwd=x/'sir-d6'
  def run(*args):
   print('RUN',str(args[0])[:84],flush=True);subprocess.run(['python3',*args],cwd=cwd,env=env,check=True)
  gen=['lab/'+z for z in ('fit30.cpp','flex30.hpp','retrain30.cpp','flexscore30.cpp','ctc30.py','rd30.py','replay30.cpp','time30.py','clock30.py')]+['work/'+z['file']for z in tab30('cards')]
  for s in gen:(cwd/'path30'/s).unlink()
  run('path30/lab/restore30.py')
  for f in gen:assert sha(cwd/'path30'/f)==sha(r30/f),f
  run('path30/lab/verify30.py')
  run('path30/lab/paper30.py');assert sha(cwd/'path30/release/SIR-D6-30.md')==sha(pub30/'SIR-D6-30.md')
  run('path30/lab/book30.py')
  host=p/'e10-q2/HHI'
  run('path28/lab/host28.py',host)
  run('path30/lab/pack30.py',host)
  for q in tab30('cards'):
   f=q['name']+'/Read'+q['name'];assert sha(work30/f)==sha(cwd/'path30/work'/f),f
  for f in ('fit30','retrain30','flexscore30','train30','integer30','instance30'):
   run('-c',f'from thirty import build30;build30("{f}",["-w"])')
  print('verified',len(gen),'generated files, three decoders byte-for-byte, six offline programs compiled',flush=True)
if __name__=='__main__':check(pack())
