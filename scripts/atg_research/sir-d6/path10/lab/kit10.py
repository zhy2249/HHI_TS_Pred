from ten import *
import tempfile,zipfile
note=r'''# Scale4 和 Scale8 的复核

`sir-d6/path10/release` 含本阶段报告、工作簿、模型冻结和程序指纹。`sir-d6/path10/work/V2.dat` 是 Scale4，`V8.dat` 是 Scale8。没有原始视频、重建视频、逐事件训练轨迹或旧码流。请保持解压目录层次。

## 复算

以下命令在解压根目录运行。使用 Python 3.10、NumPy 以及支持 AVX2 的 C++17 编译器。表格核验可直接运行 verify10.py，恢复参数时先执行转换命令。后一部分恢复模型、读出和更新参数，原生解码程序还需本项目已构建的 NJ3-Q2 宿主。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export OPENBLAS_NUM_THREADS=1
python3 -B path10/lab/verify10.py
python3 -B -c "from ten import build10; [build10(k, ['-w']) for k in ('cast10f','replay10','fresh10','metric10')]"
path10/work/cast10f 0 1 13
python3 -B path10/lab/basis10.py fresh/C16_0_13
python3 -B path10/lab/verify10.py
python3 -B path10/lab/make10.py /实际路径/e10-q2/HHI
```

实验程序以 `sir-d6` 为工作目录，相对路径读取模型。`make10.py` 为唯一正确的构建入口。`build10.py` 留作原冻结记录，其中沿用的路径表名写错，已在 make10.py 更正。重复构建比对时可用 `D6_BUILD_PATH` 映射编译器中的源码路径。实验原型只接受 0xD65A 或 0xD68A，旧程序与旧文件仍可单独使用。

## 研究材料的边界

`work/train.txt`、`select.txt` 和 `check.txt` 提供清单，完整重放还需要历史工作区和旧轨迹。已有训练资料时，编译后以 `path10/work/fresh10 13 0 2 0` 训练，两路标识 0 和 1，最后一个参数为原优化器保存的轮次。拟合结果选第 13 轮完整强度。使用 `path10/work/metric10 6 fresh/C16_0_13` 重新计算训练侧矩阵，6 代表 Flow 的读写结构。包中已提供必要的浮点参数和矩阵，模型恢复不需要重新训练。`proofmath10.py` 验证有限维反例。`verify10.py` 从记录复算开发集、复核组、四点、单 QP 和时间，不能代替实际解码。

`record10.py` 负责仅用于诊断的语法采集，`screen10.cpp` 和 `pursuit10.cpp` 为不同复杂度的条件校准，`transfer10.cpp` 含不可部署的同帧及未来信息对照。`resume10.cpp`、`slow10.cpp` 对应固定衰减与同一第六轮起点的同步衰减。`charge10.py`、`ctc10.py`、`proof10.py`、`time10.py` 依赖已归档的完整历史工作区和本轮指定输入。`replay10.cpp` 是固定决策的算术码流写出与回读程序，`decoder10.cpp` 经原生程序调用，不含编码端模式搜索。没有启动全帧测试、服务器测试或 DQ8。
'''
def kit():
 files=set()
 for d in [lab]+[root/('path'+str(i)+'/lab')for i in range(2,11)]:
  for f in d.iterdir():
   if f.suffix not in ['.hpp','.h','.py','.inc','.cpp','.md']or f.name.startswith(('publish','kit','archive')):continue
   if f.suffix=='.py'and d not in [lab,lab10]and f.name not in ['pack.py','streams.py','six.py','seven.py','eight.py','nine.py']:continue
   files.add(f)
 files.update((p/'e10-q2/ledger').glob('*.py'))
 for path in (pub10/'frozen.json',pub9/'frozen.json'):
  files.add(path);files.update((root/f).resolve() for f in json.loads(path.read_text())['files'])
 files.update(tb10.glob('*.csv'));files.update(pub10.glob('*.json'));files.update(pub10.glob('*.md'));files.update(pub10.glob('*.xlsx'))
 files.update([root/'SIR-D6-v3.md',t/'cohort.csv',d5/'tables/targets.csv',d5/'tables/bv_points.csv',work10/'Stage10VLC.cpp',work10/'TagNode.cpp',d5/'meta/E10Probability.h',d5/'meta/family.h'])
 for tag in ['path2/tables/arithmetic.csv','path9/release/SIR-D6-09.md','path8/release/SIR-D6-08.md','path7/release/SIR-D6-07.md','path6/release/SIR-D6-06.md','path5/release/SIR-D6-05.md','path3/release/SIR-D6-03.md']:
  files.add(root/tag)
 files.update(work/(k+'.txt')for k in ['train','select','check'])
 files.update(root/'path2/work'/k for k in ['TagReader.cpp','StageBin.cpp','StageVLC.cpp'])
 files.update(work/(k+'.cpp')for k in ['BinDecoder','CABACReader','VLCReader'])
 files.update(tb9/(tag+'.csv') for tag in ['verified_train','verified_select','verified_check','BVI'.lower()+'_bits','ctc','memory','catalog','Dtrain16'])
 files.update((work10/'fresh').glob('C16_0_13*'))
 files.update([r10/'logs/gradtest',r10/'logs/mstat'])
 out=pub10/'SIR-D6-10-materials.zip'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  table=[]
  for f in sorted(files):
   assert f.is_file()and not f.is_symlink()and f.stat().st_size,f
   name=str(f.relative_to(p))
   if f.suffix in ['.txt','.md','.hpp','.cpp','.h','.inc','.py','.json','.csv']:
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY',f.read_bytes()),f
   z.write(f,name);table.append(sha(f)+'  '+name)
  z.writestr('README.md',note);table.append(hashlib.sha256(note.encode()).hexdigest()+'  README.md')
  z.writestr('SHA256SUMS','\n'.join(table)+'\n')
 with out.open('rb')as h:os.fsync(h.fileno())
 print('archive',len(files),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work10) as temp:
  a=Path(temp)
  with zipfile.ZipFile(out) as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  for cmd in [['python3','-B','path10/lab/verify10.py'],['python3','-B','-c','from ten import build10;[build10(s,["-w"])for s in ("cast10f","replay10","fresh10","metric10")]'],['path10/work/cast10f','0','1','13'],['python3','-B','path10/lab/basis10.py','fresh/C16_0_13'],['python3','-B','path10/lab/verify10.py'],['python3','-B','path10/lab/make10.py',p/'e10-q2/HHI']]:
   print(cmd[0],cmd[1],flush=True);subprocess.run(cmd,cwd=b,env=env,check=True)
  for tag in ['Read10','fresh/C16_0_13.int','V0.dat','V1.dat','V2.dat','V8.dat']:assert sha(work10/tag)==sha(b/'path10/work'/tag),tag
  print('restored',sha(work10/'Read10'))
if __name__=='__main__':kit()

