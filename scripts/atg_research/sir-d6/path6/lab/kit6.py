from six import *
import tempfile,zipfile
note=r'''# SIR-D6-06　条件概率的均值约束与路径末端写回

`sir-d6/path6/release` 保存报告、工作簿、冻结清单和程序身份。保留原 567、早期 C8 的数学与核心实现材料，以及独立的上下文反馈初筛附记。压缩包不含原始视频、码流、可执行程序、逐事件训练轨迹或个人配置。

## 独立复算

使用 Python 3.10 及以上。按以下命令从压缩包的解压目录执行。第一项核验全部文件，第二项重算统计结果，不执行视频解码。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path6/lab:lab
python3 -B path6/lab/verify6.py
```

候选和对照详见 `path6/tables/catalog.csv`。原始解码记录、程序及码流的指纹在 `ctc.csv` 和 `match.csv`。压缩包复核覆盖身份清单、本地记录的一致性、逐片平均、BD-rate、单点替换、计时和归因。要重新验证原始流，需要对应本机存档。

## 整数模型与小例子

GCC、AVX2、OpenMP 环境下在一个单独解压副本执行以下命令。restore6 从 J3 第六轮浮点检查点还原未裁剪的整数权值。pack6 重新删去不可达入口，生成 Fold16.bin。Drift16 使用已有的 H2_8.dat。example6 枚举离散输出界限、反射和对 S 的单调性，另打印报告中的 16 个数值步骤。verify6 核对重新生成的权值指纹。

```bash
python3 -B -c 'from six import compile6; [compile6(k,["-w"]) for k in ("restore6","pack6","example6","replay6")]'
path6/work/restore6
path6/work/pack6
path6/work/example6
python3 -B path6/lab/verify6.py
```

## 有原宿主时的编译和重放

- 在上述目录用 `python3 -B path6/lab/build6.py /实际路径/e10-q2/HHI` 构建 `path6/work/Read06`。原宿主需要已有 567 能力、生成的 build/vscode-r 工程、静态库和对象。程序使用 sir-d6 为当前目录，按 SPS 中的 0xD686 或 0xD646 选择权值并核验内容。若编译路径不同，设置 D6_BUILD_PATH 为原 sir-d6 构建目录可对齐断言里的源码路径。打包时从独立副本重建并比对。此版本为研究实现，未提供全工程视频编码器。
- `replay6.cpp` 使用已有次序、输入和节点位置，逐位执行算术写入与独立读回。`charge6.py` 负责 35 条冻结复核流，`ctc6.py` 负责既有 44 条短窗，`proof6.py` 验证封装和解码，`time6.py` 负责已授权的六点计时。这些脚本依赖工作区的历史程序、原始输入和旧流。手头仅有此包时请直接使用独立复算。
- 从零重训依赖 `work/train.txt` 指定的 77 条 BVI 丰富轨迹及配套的节点位置。先运行 `path6/work/foldtrain 6`，再运行 `path6/work/foldscore select 6`。`wordprice.cpp` 生成开发集对照，`sweep.cpp` 核验不同状态，`verify.cpp` 用标量读取与紧凑模型逐事件交叉检查。压缩包附带冻结版本全部运行必要权值。除原生解码原型外，上述 C++ 程序均可用 six.compile6 编译。
- 诊断脚本依赖本机相对目录。原始 BVI/CTC 数据不得混作独立盲评。未在 CTC 进行训练或选型，不包含原上下文反事实更改，也不涉及正式全帧或服务器任务。'''
def kit():
 files=set()
 files.update((root/f).resolve() for f in json.loads((root/'path5/release/frozen.json').read_text())['files'])
 for d in [lab]+[root/('path'+str(i)+'/lab')for i in range(2,7)]:
  for f in d.iterdir():
   if f.suffix not in ['.hpp','.h','.py','.inc','.cpp','.md']or f.name.startswith(('publish','kit','archive')):continue
   if f.suffix=='.py'and d not in [lab,srcdir]and f.name not in ['pack.py','streams.py']:continue
   if d==srcdir and f.name in ('adapt6.py','checks6.py'):continue
   files.add(f)
 files.update((p/'e10-q2/ledger').glob('*.py'))
 files.update((root/f).resolve()for f in json.loads((dist/'frozen.json').read_text())['files'])
 files.update(tb.glob('*.csv'));files.update(dist.glob('*.json'));files.update(dist.glob('*.md'));files.update(dist.glob('*.xlsx'))
 files.update([root/'SIR-D6.md',t/'cohort.csv',d5/'tables/targets.csv',wk/'Stage6VLC.cpp',wk/'TagNode.cpp',r0/'logs/example'])
 for tag in ['path5/tables/bvi_bits.csv','path5/tables/ctc.csv','path5/tables/match.csv','path5/tables/Htrain16.csv','path5/release/SIR-D6-05.md','path5/release/SIR-D6-05-context.md','path4/release/SIR-D6-04.md','path3/release/SIR-D6-03.md','path2/release/SIR-D6-02.md','path2/tables/arithmetic.csv','path5/work/H16_2_6.bin','path5/tables/memory.csv']:
  files.add(root/tag)
 for tag in ['train','select','check']:
  files.add(root/('path5/tables/branch_'+tag+'_points.csv'));files.add(work/(tag+'.txt'))
 files.update(root/'path2/work'/k for k in ['TagReader.cpp','StageBin.cpp','StageVLC.cpp'])
 files.update(work/(k+'.cpp')for k in ['BinDecoder','CABACReader','VLCReader'])
 files.update(wk.glob('J16_*_6.bin'));files.update(wk.glob('W*_*.dat'))
 out=dist/'SIR-D6-06-materials.zip'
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
 with tempfile.TemporaryDirectory(dir=wk) as temp:
  a=Path(temp)
  with zipfile.ZipFile(out) as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path6/lab:lab',D6_BUILD_PATH=str(root))
  for cmd in [['python3','-B','-c','from six import compile6;[compile6(k,["-w"])for k in ("restore6","pack6","example6","replay6")]'],['path6/work/restore6'],['path6/work/pack6'],['path6/work/example6'],['python3','-B','path6/lab/verify6.py'],['python3','-B','path6/lab/build6.py',p/'e10-q2/HHI']]:
   subprocess.run(cmd,cwd=b,env=env,check=True)
  for tag in ['Read06','Fold16.bin','W3_8.dat']:assert sha(wk/tag)==sha(b/'path6/work'/tag),tag
  print('restored',sha(wk/'Read06'))
 with out.open('rb')as h:os.fsync(h.fileno())
if __name__=='__main__':kit()
