from nine import *
import tempfile,zipfile
note=r'''# SIR-D6-09　Flow4 与 Flow8

报告和工作簿、模型和程序身份清单在 `sir-d6/path9/release`。不含原视频、码流、大型逐事件轨迹、程序二进制或私有配置。

## 无视频的核验

在解压根目录执行。使用 Python 3.10 或更高版本。统计复核使用标准库，最后一条恢复核心参数需要 NumPy。压缩包复算针对已有记录，不能替代原生流解码。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path9/lab:path8/lab:path7/lab:path6/lab:lab
python3 -B path9/lab/verify9.py
python3 -B path9/lab/shrink9.py
```

## 从检查点恢复并编译

在单独的解压副本执行以下命令。需要 GCC、OpenMP 与 AVX2。bakedual 从全部 D 组第 4、6 轮浮点检查点生成中间整数文件，shrink9 根据冻结的有序标量量化中心及输入权值重新打包并核验已有 F80.dat、F40.dat。

```bash
python3 -B -c 'from nine import build9; [build9(s,["-w"]) for s in ("bakedual","replay9","check9","testdual")]'
path9/work/bakedual
python3 -B path9/lab/shrink9.py
python3 -B path9/lab/verify9.py
python3 -B path9/lab/build9.py /实际路径/e10-q2/HHI
```

check9 和 testdual 运行数值梯度检查，使用工作区已有第一条 BVI 轨迹。这两个程序只验证编译，不在上述命令中运行。最后一项需要已有 567 的 NJ3-Q2 宿主、生成的 build/vscode-r 及静态库和对象。Read09 以 sir-d6 为运行目录，读取身份 0xD659 或 0xD689。设置 D6_BUILD_PATH 可以将断言中的路径映射为原始构建路径。在同一宿主上已通过独立副本的程序指纹复核。

## 实现结构

- `transport9.hpp` 和 `dual9.hpp` 为从原模型训练协议扩展出的两种训练模型。`train9.cpp` 与 `fitdual.cpp` 均运行 6 轮，输入 work/train.txt 列出的 77 个文件。`score9.cpp`、`ratedual.cpp` 使用参数 select 6。`view9.cpp` 为原对角模型的观测核，`gram9.cpp` 增加秩一耦合。对后者使用参数 `6 D16_6_6`。启用真实轨迹时需要旧 BVI 文件、配套字段及进入位置。
- 在具备拟合结果的情况下可以用 `basis9.py` 重做联合压紧和写入值的动态规划。包内保留该步骤的拟合曲率、浮点 D 检查点和选择的码表。完整评估脚本仍依赖原历史工作区。
- `flat9.hpp`、`sparse9.hpp` 为直接部署原型。`integer9.hpp` 为未展开时的解释器对照。路径展开规则由 `emit9.py` 和旧版 Proj4 原路由产生。`match9.cpp` 按 select、train、check 分别比较。`clock9.cpp` 的 CPU 测量仅覆盖预测和状态。编解码用的原始概率窗口未变更。
- `replay9.cpp`、`charge9.py`、`ctc9.py`、`proof9.py` 与 `time9.py` 需要历史文件和旧流。独立程序按已定语法写出载荷，使用原生解码执行一致性验证。未做原视频编码器的闭环搜索或完整编码计时。仅复核原 44 个窗口，不提交正式全帧、服务器或 DQ8 任务。'''
def kit():
 files=set()
 for d in [lab]+[root/('path'+str(i)+'/lab')for i in range(2,10)]:
  for f in d.iterdir():
   if f.suffix not in ['.hpp','.h','.py','.inc','.cpp','.md']or f.name.startswith(('publish','kit','archive')):continue
   if f.suffix=='.py'and d not in [lab,lab9]and f.name not in ['pack.py','streams.py','six.py','seven.py','eight.py']:continue
   if d==lab9 and f.name in ('port9.py','guard9.py'):continue
   files.add(f)
 files.update((p/'e10-q2/ledger').glob('*.py'))
 for path in [pub9/'frozen.json',pub8/'frozen.json']:
  files.add(path);files.update((root/f).resolve() for f in json.loads(path.read_text())['files'])
 files.update(tb9.glob('*.csv'));files.update(pub9.glob('*.json'));files.update(pub9.glob('*.md'));files.update(pub9.glob('*.xlsx'))
 files.update([root/'SIR-D6.md',root/'SIR-D6-v3.md',t/'cohort.csv',d5/'tables/targets.csv',d5/'tables/bv_points.csv',work9/'Stage9VLC.cpp',work9/'TagNode.cpp',d5/'meta/E10Probability.h',d5/'meta/family.h'])
 for tag in ['path8/tables/catalog.csv','path8/tables/bvi_bits.csv','path8/tables/ctc.csv','path8/tables/memory.csv','path8/release/SIR-D6-08.md','path7/release/SIR-D6-07.md','path6/release/SIR-D6-06.md','path5/release/SIR-D6-05.md','path4/release/SIR-D6-04.md','path3/release/SIR-D6-03.md','path2/tables/arithmetic.csv','path6/tables/Jtrain16.csv','path8/work/directions.bin','path8/tables/projections.csv']:
  files.add(root/tag)
 files.update(work/(k+'.txt')for k in ['train','select','check'])
 files.update(root/'path2/work'/k for k in ['TagReader.cpp','StageBin.cpp','StageVLC.cpp'])
 files.update(work/(k+'.cpp')for k in ['BinDecoder','CABACReader','VLCReader'])
 files.update(tb8/('match_'+tag+'.csv')for tag in ('select','train','check'))
 for pat in ['D16_*_4.bin','D16_*_6.bin','T16_*_6.bin','*.gram','*.pal','*.dat','*.txt','D6exact.int','D6_shift*.int']:
  files.update(work9.glob(pat))
 files.update(r9/'logs'/t for t in ('gradient','gradientdual','gstats'))
 out=pub9/'SIR-D6-09-materials.zip'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  table=[]
  for f in sorted(files):
   assert f.is_file()and not f.is_symlink(),f
   name=str(f.relative_to(p))
   if f.suffix not in ['.dat','.bin','.param','.xlsx']:
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY',f.read_bytes()),f
   z.write(f,name);table.append(sha(f)+'  '+name)
  z.writestr('README.md',note);table.append(hashlib.sha256(note.encode()).hexdigest()+'  README.md')
  z.writestr('SHA256SUMS','\n'.join(table)+'\n')
 print('archive',len(files),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work9) as temp:
  a=Path(temp)
  with zipfile.ZipFile(out) as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  for cmd in [['python3','-B','-c','from nine import build9;[build9(s,["-w"])for s in ("bakedual","replay9","check9","testdual")]'],['path9/work/bakedual'],['python3','-B','path9/lab/shrink9.py'],['python3','-B','path9/lab/verify9.py'],['python3','-B','path9/lab/build9.py',p/'e10-q2/HHI']]:
   subprocess.run(cmd,cwd=b,env=env,check=True)
  for tag in ['Read09','D16_6_6.int','F80.dat','F40.dat']:assert sha(work9/tag)==sha(b/'path9/work'/tag),tag
  print('restored',sha(work9/'Read09'))
 with out.open('rb')as h:os.fsync(h.fileno())
if __name__=='__main__':kit()
