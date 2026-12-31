from twentynine import *
import zipfile,tempfile
help29=r'''# SIR-D6-29　同一组读出权值的预测与在线适应

从 `sir-d6/path29/release/SIR-D6-29.md` 和同目录工作簿开始。本包包括本轮代码、表格、三份冻结模型、旧版生成依赖与项目现有分析程序，供研究复算。未附视频、原始测试码流、逐事件训练轨迹、独立 HHI 工程和已链接程序。固定决策写入器不是完整视频编码器。

## 无视频复算

Linux 小端 x86-64，Python 3.10，NumPy 2.2.6，GNU C++17 和 OpenMP。命令从解压目录执行。保留父目录相对布局。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=$(printf 'path%s/lab:' $(seq 29 -1 6))lab
mkdir -p path29/logs
python3 path29/lab/restore29.py
python3 path29/lab/verify29.py
python3 path29/lab/paper29.py
python3 path29/lab/book29.py
```

复算从已有聚合量、量化参数、逐点摘要和命令输出记录开始。包括位宽与哈希、逐帧传参正逆、其他模型的消融、七种训练输入、重放摘要、算术费用、参考点、分量积分和时间统计。没有视频材料时不能重新解码和重新实测速度。

## 原生解码器与独立整数重放

使用本项目 567 的 NJ3-Q2 HHI 参考工程、同版 GNU 工具链、已构建参考程序和构建目录。HHI29 指向其根目录。若需比较链接哈希，另把环境变量 D6_BUILD_PATH 设置成原构建时的 sir-d6 绝对目录，编译器会用这个路径映射文件名。该映射不改变算法。参考工程位置、编译器和链接库也会影响程序哈希。

```bash
python3 path28/lab/host28.py "$HHI29"
python3 path29/lab/build29.py "$HHI29"
path29/work/Lean29/ReadLean29 -b "$LEAN29_STREAM" --SEIDecodedPictureHash=1
```

每个读取器均从 sir-d6 目录运行，只接受本版标识。参考程序使用原 HHI 的 Current。原生 SSE4.1 程序使用同样的 CommonLib，更新处见 `RouteBin.cpp`，参数读取见 `wire29.hpp`，算术见 `merge29.hpp`。整数写入器使用本机训练构建方式，输入为历史轨迹和同一原始码流的分段。所有拟合均只接受原研究目录中的 BVI 训练流。此前目录中的旧数据依赖和部署方式见旧包说明。

## 有匹配的 77 条训练轨迹和 25 条开发轨迹时

建议另建实验副本保留本包中的原始表格。以下命令需要对应的 BVI 二元符号、地址、预处理历史与逐流摘要。本机实测内存峰值约 3 GiB，使用两个线程。独立样本测试不重新求取 Lite28。先在工作副本准备相同的输入布局，再运行以下步骤。

```bash
python3 path29/lab/table29.py
python3 path29/lab/split29.py
python3 -c 'from twentynine import build29; [build29(k,["-w"]) for k in ("pace29","review29","merge29","audit29","splits29","hold29")]'
path29/work/pace29 0 1 2 3
path29/work/review29 pace R{0,1,2,3}e{0,4,8,12}
python3 path29/lab/review29.py pace
path29/work/merge29
python3 path29/lab/review29.py merge
path29/work/audit29
path29/work/splits29
cmp path29/work/R1e12.act path29/work/SFull.act
path29/work/hold29
python3 path29/lab/review29.py split
python3 path29/lab/variance29.py
python3 path29/lab/plan29.py
```

训练脚本内部先核对 Lite28 的基线概率序列。开发验证、历史复核和已授权短窗评估分别在 bvi29.py、seal29.py、ctc29.py、proof29.py 中。原研究环境完整时可用 clock29.py verify 复核计时日志。新的计时需使用空的计时目录，不能把复算结果当作新测量。本包的七种拟合方式完全不需要 CTC。先按报告规定的分区、基线和窗口核对身份，不附自动提交服务器或批量全帧的入口。
'''
def pack():
 old=pub28/'SIR-D6-28-materials.zip'
 assert sha(old)=='eca544249ea2f5f6b12c9bcaf3520737c5168c600937eb2acc465f80b1879755'
 out=pub29/'SIR-D6-29-materials.zip';info={}
 retained=[v for v in lab29.iterdir()if v.suffix in ('.py','.cpp','.hpp')and not v.name.startswith(('kit','publish'))]
 retained+=list(tb29.glob('*.csv'))+list(pub29.glob('*.md'))+list(pub29.glob('*.json'))+list(pub29.glob('*.xlsx'))
 retained+=[v for v in work29.iterdir()if v.is_file()and v.suffix in ('.bin','.act','.real','.values','.model','.f32','.f64','.i8','.txt','.grid','.i32')and v.name!='allow']
 for x in tab29('cards'):retained+=[work29/x['name']/k for k in ('Ratio28.h','RouteBin.cpp','RouteVLC.cpp')]
 with zipfile.ZipFile(old)as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as new:
  def emit(k,raw):
   assert k not in info and not k.startswith('/')and '..'not in k.split('/')
   new.writestr(k,raw);info[k]=hashlib.sha256(raw).hexdigest()
  for key in z.namelist():
   if key=='SHA256SUMS':continue
   emit(key if key!='README.md'else 'README28.md',z.read(key))
  emit('README.md',help29.encode())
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
 with tempfile.TemporaryDirectory(dir=work29)as folder:
  x=Path(folder)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(x)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],check=True,cwd=x)
  env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join(f'path{q}/lab'for q in range(29,5,-1))+':lab')
  cwd=x/'sir-d6'
  def run(*args):
   print('RUN',str(args[0])[:84],flush=True);subprocess.run(['python3',*args],cwd=cwd,env=env,check=True)
  gen=['lab/'+z for z in ('hold29.cpp','splits29.cpp','grid29.cpp','ctc29.py','bvi29.py','rd29.py','replay29.cpp','time29.py','clock29.py')]+['work/'+z['file']for z in tab29('cards')]
  for s in gen:(cwd/'path29'/s).unlink()
  run('path29/lab/restore29.py')
  for f in gen:assert sha(cwd/'path29'/f)==sha(r29/f),f
  run('path29/lab/verify29.py')
  run('path29/lab/paper29.py');assert sha(cwd/'path29/release/SIR-D6-29.md')==sha(pub29/'SIR-D6-29.md')
  run('path29/lab/book29.py')
  host=p/'e10-q2/HHI'
  run('path28/lab/host28.py',host)
  run('path29/lab/build29.py',host)
  for q in tab29('cards'):
   f=q['name']+'/Read'+q['name'];assert sha(work29/f)==sha(cwd/'path29/work'/f),f
  for f in ('pace29','review29','merge29','audit29','hold29','splits29'):
   run('-c',f'from twentynine import build29;build29("{f}",["-w"])')
  print('verified',len(gen),'generated files, three decoders byte-for-byte, six offline programs compiled',flush=True)
if __name__=='__main__':check(pack())
