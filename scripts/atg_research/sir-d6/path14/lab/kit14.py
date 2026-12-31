from fourteen import *
import tempfile,zipfile
note='''# 两种等价布局

本包包含完整 SIR-D6-13 冻结材料，并增加 SIR-D6-14 的两种等价实现。原说明见 README13.md。不含视频、原始码流和编译产物。

从解压目录运行。前 7 条命令可以用包内材料核验。构建解码器时，还需与前轮一致的 NJ3-Q2 宿主及静态库。X86-64 处理器需支持 AVX2、BMI2 和 POPCNT。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export OPENBLAS_NUM_THREADS=1
python3 -B path14/lab/fold14.py
python3 -B path14/lab/check14.py
python3 -B -c 'import result14;result14.aggregate(False)'
python3 -B path13/lab/make13.py /实际路径/e10-q2/HHI
python3 -B path14/lab/make14.py /实际路径/e10-q2/HHI
```

D6_BUILD_PATH 用于复核原编译路径映射。`from fourteen import build14` 可以构建 cost14、shape14、proof14。运行它们需要历史工作区和 BVI-DVC 原轨迹。clock14.py 仅在原试验环境执行，复用 6 个旧计时点。fixed.json 中二进制指纹为本机核验值。报告和明细在 path14/release 与 path14/tables。其余说明及模型原理见上轮报告。
'''
def kit():
 prev=pub13/'SIR-D6-13-materials.zip'
 assert sha(prev)=='ea71e38a5ba9d72f0b372ad71f7d07bccb1eaa53e3bf853d8ce28bb02f937439'
 out=pub14/'SIR-D6-14-materials.zip'
 files=[q for q in lab14.iterdir()if q.is_file()and q.suffix in {'.py','.cpp','.hpp','.md'}and not q.name.startswith(('kit','publish'))]+list(tb14.glob('*.csv'))+[r14/'logs/proof',pub14/'fixed.json',pub14/'SIR-D6-14.md',work14/'exact1.dat',work14/'exact2.dat']
 with zipfile.ZipFile(prev)as v,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  idx=[]
  def write(n,b):
   z.writestr(n,b);idx.append(hashlib.sha256(b).hexdigest()+'  '+n)
  for f in sorted(files):
   assert f.is_file()and not f.is_symlink()and f.stat().st_size
   if f.suffix!='.dat':assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',f.read_bytes()),f
   write(str(f.relative_to(p)),f.read_bytes())
  for n in v.namelist():
   if n!='SHA256SUMS':write('README13.md'if n=='README.md'else n,v.read(n))
  write('README.md',note.encode())
  z.writestr('SHA256SUMS','\n'.join(idx)+'\n')
 with out.open('rb')as f:os.fsync(f.fileno())
 print('archive',len(idx),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work14)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  cmds=[['path14/lab/fold14.py'],['path14/lab/check14.py'],['path14/lab/read14.py'],['-c','import result14;result14.aggregate(False)'],['-c','from fourteen import build14;build14("proof14",["-w"])'],['path13/lab/make13.py',p/'e10-q2/HHI'],['path14/lab/make14.py',p/'e10-q2/HHI']]
  for arg in cmds:subprocess.run(['python3','-B',*arg],cwd=b,env=env,check=True)
  for k in ['work/Read14Index','work/Read14Rank','work/exact1.dat','work/exact2.dat','tables/shape_summary.csv','tables/nominal.csv','tables/times.csv']:
   assert sha(r14/k)==sha(b/'path14'/k),k
  print('restored')
if __name__=='__main__':kit()
