from thirtytwo import *
import tempfile,zipfile
intro=r'''# SIR-D6-32　初始表与在线更新

阅读 sir-d6/path32/release/SIR-D6-32.md 与同目录工作簿。三版解码器都保留 Slim30。Warm32 全量更新，Few32 只更新选定的 24 张表，Rare32 只更新 8 张表。其他表仍参与静态预测。

## 无视频复算

环境为小端 Linux x86-64、GNU C++17、Python 3.10、NumPy 2.2.6。保留相对目录结构，从解压目录开始。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=$(printf 'path%s/lab:' $(seq 32 -1 6))lab
mkdir -p path32/logs
python3 path32/lab/verify32.py
python3 path32/lab/paper32.py
python3 path32/lab/book32.py
```

聚合计量、动态规划、选择清单、整数记录、历史验证和实际费用可从包内资料复算。原生计时重新执行需要原机器、程序和原始码流，包中未附视频、原始逐事件档、编译产物或 HHI 私有库。

## 重建实验程序

HHI32 指向包含已构建参考程序的 NJ3-Q2 HHI 根目录。原生程序使用工程既有 SSE4.1 编译条件。若比较程序哈希，还应将 D6_BUILD_PATH 设为原实验中 sir-d6 目录的绝对路径，保持编译器、工程和库位置一致。每版单独编译，自带版本识别，从 sir-d6 运行。

```bash
python3 path32/lab/emit32.py
python3 -c 'from thirtytwo import build32;[build32(n,["-w"])for n in ("write32","adj32","blend32","example32")]'
python3 path32/lab/native32.py "$HHI32"
path32/work/Few32/ReadFew32 -b "$FEW32_STREAM" --SEIDecodedPictureHash=1
```

生成文件在 path32/work 各版子目录。真实终编码写入器以原始语法决策和对应轨迹为输入，不改变编码器搜索。通过同一轮重放验证 Current 字节级回退、Slim30 身份及新程序原生重建。decoder 仅要求冻结 Slim30 模型文件和对应实验码流。在线偏差从零开始。

## 在原始研究数据副本上的附加步骤

以下命令需要相同 77 条拟合、25 条开发及 35 条历史 BVI 轨迹。请勿覆盖原有归档。只需复算表格时无需运行。

```bash
python3 path32/lab/prior32.py
path32/work/blend32 prior select
python3 path32/lab/prior32.py prior select
python3 path32/lab/weigh32.py
path32/work/blend32 weigh check
python3 path32/lab/weigh32.py report
path32/work/adj32 train credit
python3 path32/lab/adj32.py
path32/work/adj32 select project
python3 path32/lab/adj32.py select
path32/work/adj32 check project
python3 path32/lab/adj32.py check
path32/work/example32
```

check32.py 读取整数写入器生成的包，按原始 VCL 边界封装并进行独立解码。speed32.py 按已定四点试跑。verify32.py 的 native 参数要求完整的本地码流、日志及原机参考程序。原型不包含自动提交服务器、正式全帧或 DQ8 任务。
'''
def package():
 old=pub30/'SIR-D6-30-materials.zip';assert sha(old)=='6c61727c0731bdc8399bc1a1395740e9955dc6109928a732b7f258effd5eee8d'
 dest=pub32/'SIR-D6-32-materials.zip';records={}
 files=[v for v in lab32.iterdir()if v.suffix in ('.cpp','.hpp','.py') and not v.name.startswith(('publish','debug','kit','ref32'))]
 files+=list(tb32.glob('*.csv'))+[v for v in pub32.iterdir()if v.suffix in ('.md','.json','.xlsx')]
 files+=[v for v in work32.iterdir()if v.suffix in ('.i16','.i8','.f64','.f32','.txt')]
 files+=[lab31/n for n in ('state31.hpp','plain31.hpp','single31.hpp','thirtyone.py')]+[tb31/'select_actual.csv']
 for a in tab32('cards'):
  f=work32/a['label'];files.extend(f/n for n in ('Contributions32.inl','Ctx32.cpp','Ratio28.h','RouteBin.cpp','RouteVLC.cpp'))
 with zipfile.ZipFile(old)as src,zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as z:
  def add(k,v):
   assert k not in records and '..'not in k.split('/')and not k.startswith('/')
   records[k]=hashlib.sha256(v).hexdigest();z.writestr(k,v)
  for name in src.namelist():
   if name!='SHA256SUMS':add('README30.md'if name=='README.md'else name,src.read(name))
  add('README.md',intro.encode())
  for f in sorted(files):
   raw=f.read_bytes()
   if f.suffix in ('.cpp','.hpp','.inl','.h','.py','.csv','.md','.txt','.json'):assert not re.search(rb'/home/|/mnt/|/tmp/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',raw),f.name
   add('sir-d6/'+str(f.relative_to(root)),raw)
  z.writestr('SHA256SUMS',''.join(v+'  '+k+'\n'for k,v in records.items()))
 with dest.open('rb')as f:os.fsync(f.fileno())
 print('zip',len(records),dest.stat().st_size,sha(dest),flush=True)
 return dest
def test(path):
 with tempfile.TemporaryDirectory(dir=work32)as x:
  q=Path(x);b=q/'sir-d6';wd=b/'path32/work'
  with zipfile.ZipFile(path)as src:assert src.testzip()is None;src.extractall(q)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=q,check=True)
  env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join(f'path{v}/lab'for v in range(32,5,-1))+':lab')
  def run(*cmd):
   print('run',cmd[0],flush=True);subprocess.run(['python3',*cmd],cwd=b,env=env,check=True)
  run('path32/lab/emit32.py');assert sha(b/'path32/lab/write32.cpp')==sha(lab32/'write32.cpp')
  run('path32/lab/verify32.py');run('path32/lab/paper32.py');run('path32/lab/book32.py')
  assert sha(b/'path32/release/SIR-D6-32.md')==sha(pub32/'SIR-D6-32.md')
  run('-c','from thirtytwo import build32;[build32(k,["-w"])for k in ["adj32","write32","blend32","example32"]]')
  run('path32/lab/native32.py',p/'e10-q2/HHI')
  for r in tab32('cards'):
   n=r['label']
   assert sha(wd/n/('Read'+n))==r['app']
   for file in ('Contributions32.inl','Ctx32.cpp','RouteBin.cpp','RouteVLC.cpp'):assert sha(wd/n/file)==sha(work32/n/file)
  print('three decoders matched byte-for-byte, four arithmetic tools compiled')
if __name__=='__main__':test(package())

