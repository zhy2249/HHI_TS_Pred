from thirteen import *
import tempfile,zipfile
note=r'''# PrismS、PrismH 的拟合、读出与短窗验证

`sir-d6/path13/release` 包含报告、27 页工作簿和冻结模型清单。`path13/lab` 含本次原型，保留上游必要参数、接入代码、验证和数学说明。没有视频、完整码流、逐事件记录和编译产物。`sufficient.npz` 是 19 个 BVI 拟合片源共用的压缩二阶统计，支持逐字节恢复两版模型。

## 独立复核

在解压根目录运行。需要 Python、NumPy、GNU C++17、AVX2。最后一行额外需要 NJ3-Q2 567 编译宿主和现有对象。原生程序运行目录为 `sir-d6`。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export OPENBLAS_NUM_THREADS=1
python3 -B path13/lab/restore13.py
python3 -B path13/lab/verify13.py
python3 -B -c 'from thirteen import build13; [build13(k,["-w"]) for k in ("example13","match13","replay13","bound13")]'
path13/work/example13
python3 -B path13/lab/make13.py /实际路径/e10-q2/HHI
```

Read13 分别识别 0xD65D 和 0xD68D，使用原始 Current 解码器和原流恢复基准。`D6_BUILD_PATH` 可映射源路径以复核构建。独立复算不需要外部视频。重放、原生解码和计时需要原工作区及历史文件。

- `record13.py` 和 `observer13.hpp` 采集与核验原模型。`probe13.cpp`、`pool13.cpp`、`group13.cpp` 的拟合和开发入口使用 train、select 分组。逐流缓存可重新生成。
- `lloyd13.py` 解加权分组，`bound13.py` 把冻结权值转成紧凑布局，`bound13.cpp` 核验定点概率。`blend13.hpp` 和 `prism13.hpp` 实现因果更新。`match13.cpp` 做全预测路径互核。
- `charge13.py` 固定决策 BVI 复核。`ctc13.py` 封装和原生验证，`proof13.py` 核验身份，`time13.py` 同核计时。`fees13.py` 分解名义和整数码量，`rd13.py` 计算曲线。`book13.py` 可刷新工作簿。没有启动重新编码和服务器作业。
'''
def kit():
 files=set()
 for d in [lab]+[root/f'path{i}/lab'for i in range(2,14)]:
  for f in d.iterdir():
   if f.suffix not in ('.hpp','.h','.cpp','.inc','.py','.md')or f.name.startswith(('publish','kit','assemble','archive')):continue
   if f.suffix=='.py'and d not in (lab,lab13)and f.name not in ('pack.py','streams.py','six.py','seven.py','eight.py','nine.py','ten.py','eleven.py','twelve.py','port12.py','insert12.py'):continue
   files.add(f)
 for z in (pub13/'frozen.json',pub12/'frozen.json'):
  files.add(z);files.update((root/k).resolve()for k in json.loads(z.read_text())['files'])
 files.update((p/'e10-q2/ledger').glob('*.py'))
 files.update(f for f in tb13.glob('*.csv')if 'removed'not in f.name)
 files.update(pub13.glob('*.json'));files.update(pub13.glob('*.md'));files.update(pub13.glob('*.xlsx'))
 files.update([t/'cohort.csv',d5/'tables/targets.csv',d5/'tables/bv_points.csv',d5/'meta/E10Probability.h',d5/'meta/family.h',work13/'TagNode.cpp',work13/'Stage13VLC.cpp',work13/'sufficient.npz'])
 files.update(work/(k+'.txt')for k in ['train','select','check'])
 files.update(root/'path2/work'/k for k in ['TagReader.cpp','StageBin.cpp','StageVLC.cpp'])
 files.update(tb12/(k+'.csv')for k in ['verified_train','verified_select','verified_check','catalog','ctc','memory','bvi_bits','sources_check','sources_ctc'])
 files.update(root/t for t in ['path2/tables/arithmetic.csv','path4/tables/sources_train.csv','path4/tables/sources_select.csv','path12/release/SIR-D6-12.md','path11/release/SIR-D6-11.md','path10/release/SIR-D6-10.md','path9/release/SIR-D6-09.md','path8/release/SIR-D6-08.md'])
 out=pub13/'SIR-D6-13-materials.zip'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  idx=[]
  for f in sorted(files):
   assert f.is_file()and not f.is_symlink()and f.stat().st_size,f
   name=str(f.relative_to(p))
   if f.suffix in ('.csv','.cpp','.inc','.py','.hpp','.txt','.md','.json','.h'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',f.read_bytes()),f
   z.write(f,name);idx.append(sha(f)+'  '+name)
  z.writestr('README.md',note);idx.append(hashlib.sha256(note.encode()).hexdigest()+'  README.md')
  z.writestr('SHA256SUMS','\n'.join(idx)+'\n')
 with out.open('rb')as f:os.fsync(f.fileno())
 print('archive',len(files),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work13)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  for k in ['work/atom3.dat','work/atom13.dat']:(b/'path13'/k).unlink()
  for cmd in [['python3','-B','path13/lab/restore13.py'],['python3','-B','path13/lab/verify13.py'],['python3','-B','-c','from thirteen import build13;[build13(k,["-w"])for k in ("example13","replay13","match13","bound13")]'],['path13/work/example13'],['python3','-B','path13/lab/make13.py',p/'e10-q2/HHI']]:
   print(cmd[0],cmd[1:2],flush=True);subprocess.run(cmd,cwd=b,env=env,check=True)
  for k in ['work/Read13','work/atom3.dat','work/atom13.dat']:assert sha(r13/k)==sha(b/'path13'/k),k
  print('restored',sha(work13/'Read13'))
if __name__=='__main__':kit()
