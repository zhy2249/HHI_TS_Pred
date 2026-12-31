from twelve import *
import tempfile,zipfile
note=r'''# Axis8 和 Axis4 的训练与验证

`sir-d6/path12/release` 包含报告、工作簿和模型清单。编解码关键代码位于 `path12/lab`，保留必要的 Pulse 参数和路径头文件。新权值已经在 `priors12.hpp` 中，使用一次性拟合统计量 `lag_moments.npy` 可以逐字节恢复。未打包视频、原始码流、逐事件轨迹、临时缓存和编译产物。

## 独立复核

在解压根目录执行。需要 Python、NumPy，构建要求 C++17 和 AVX2。最后一行还需要与本轮一致的 NJ3-Q2 567 宿主及其既有静态库与对象。解码运行目录为 `sir-d6`。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export OPENBLAS_NUM_THREADS=1
python3 -B path12/lab/restore12.py
python3 -B path12/lab/verify12.py
python3 -B -c 'from twelve import build12; [build12(k,["-w"]) for k in ("replay12","match12","link12","pilot12")]'
python3 -B path12/lab/make12.py /实际路径/e10-q2/HHI
```

独立复算用 19 个拟合源的合计二阶量，不使用 CTC 参数。包内记录可以重算四点、单 QP、计时及部分机制消融，原生逐帧复核另需原工作区中的视频码流。`D6_BUILD_PATH` 可映射源码路径，复核环境使用了相同编译宿主。程序 Read12 识别 0xD65C 和 0xD68C。使用原流及原程序恢复 Current。

## 实验入口

- `observe12.cpp`、`signal12.cpp` 和 `screen12.py` 检查上下文残差，未用于最终原型。若重建逐事件缓存，先在含历史输入的工作区运行 observe12 的 train 和 select。该缓存可再生且本次已清理。
- `link12.cpp` 和 `link12.py` 对历史 BVI 轨迹拟合。`pilot12.py`、`pilot12.cpp` 是内存与方向对照。`match12.cpp` 对原 Pulse 每事件计价和新增符号位置顺序作核验。
- `replay12.cpp` 实现固定编码路径的实际算术写出与回读。`insert12.py` 将读取位置的逻辑接入原生程序，`decoder12.cpp`、`spatial12.hpp` 和 `lag12.hpp` 负责同步。`collect12.py`、`charge12.py`、`ctc12.py`、`proof12.py` 与 `time12.py` 需要项目原有的试验环境和清单。额外位置文件仅供回放，不是原生解码依赖。
- 增量参考 Axis4 对 Pulse4、Axis8 对 Pulse8。各自的原模型指纹都在冻结资料中。没有新增原视频搜索、全帧、服务器和 DQ8 作业。
'''
def kit():
 files=set()
 for d in [lab]+[root/f'path{i}/lab'for i in range(2,13)]:
  for f in d.iterdir():
   if f.suffix not in ('.hpp','.h','.cpp','.inc','.py','.md') or f.name.startswith(('publish','kit','assemble','archive')):continue
   if f.suffix=='.py' and d not in (lab,lab12)and f.name not in ('pack.py','streams.py','six.py','seven.py','eight.py','nine.py','ten.py','eleven.py','paper10.py','style11.py','book11.py'):continue
   files.add(f)
 for z in (pub12/'frozen.json',pub11/'frozen.json'):
  files.add(z);files.update((root/k).resolve()for k in json.loads(z.read_text())['files'])
 files.update((p/'e10-q2/ledger').glob('*.py'))
 files.update(f for f in tb12.glob('*.csv')if 'removed'not in f.name)
 files.update(pub12.glob('*.json'));files.update(pub12.glob('*.md'));files.update(pub12.glob('*.xlsx'))
 files.update([t/'cohort.csv',d5/'tables/targets.csv',d5/'tables/bv_points.csv',d5/'meta/E10Probability.h',d5/'meta/family.h',work12/'TagNode.cpp',work12/'Stage12VLC.cpp',work12/'lag_moments.npy'])
 files.update(work/(k+'.txt')for k in ['train','select','check'])
 files.update(root/'path2/work'/k for k in ['TagReader.cpp','StageBin.cpp','StageVLC.cpp'])
 files.update(tb11/(k+'.csv')for k in ['verified_train','verified_select','verified_check','catalog','ctc','memory','bvi_bits'])
 files.update(root/t for t in ['path2/tables/arithmetic.csv','path4/tables/sources_train.csv','path4/tables/sources_select.csv','path11/release/SIR-D6-11.md','path10/release/SIR-D6-10.md','path9/release/SIR-D6-09.md','path8/release/SIR-D6-08.md'])
 out=pub12/'SIR-D6-12-materials.zip'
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
 with tempfile.TemporaryDirectory(dir=work12)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  for k in ['work/link.w','work/lag12.dat','lab/priors12.hpp']:(b/'path12'/k).unlink()
  for cmd in [['python3','-B','path12/lab/restore12.py'],['python3','-B','path12/lab/verify12.py'],['python3','-B','-c','from twelve import build12;[build12(k,["-w"])for k in ("replay12","match12","link12","pilot12")]'],['python3','-B','path12/lab/make12.py',p/'e10-q2/HHI']]:
   print(cmd[0],cmd[1:2],flush=True);subprocess.run(cmd,cwd=b,env=env,check=True)
  for k in ['work/Read12','work/link.w','work/lag12.dat','lab/priors12.hpp']:assert sha(r12/k)==sha(b/'path12'/k),k
  print('restored',sha(work12/'Read12'))
if __name__=='__main__':kit()

