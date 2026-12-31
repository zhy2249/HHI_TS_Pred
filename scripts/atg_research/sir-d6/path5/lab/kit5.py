from five import *
import tempfile,zipfile
note='''# SIR-D6-05　C8 与 C4 节点共享研究包

先核对根目录 `SHA256SUMS`，再进入 `sir-d6`。报告、上下文附记、工作簿和两份冻结清单放在 `path5/release`。未附原始视频、码流、大型轨迹、编译产物或个人配置。

## 不需要视频的复算

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path5/lab:lab
python3 -B path5/lab/verify5.py
python3 -B -c 'from five import compile5;compile5("example5")'
path5/work/example5
```

Python 3.10 或更高版本的标准库可以执行第一项验证。按原始协议核对各分组及冻结指纹，重算 BVI 整数对照、CTC 各分量 BD-rate、逐点替换、计时敏感性相关的中位数、实际码量和原上下文试算。该步骤只复核已有记录，不能代替新的视频编解码。数字例需要 GCC、OpenMP 和 AVX2。工作簿可在副本中用 `python3 -B path5/lab/book5.py` 重新生成。

## 模型恢复、编译与身份

- 模型结构从 `path5/lab/coarse.hpp`、`switch.hpp`、`intgate.hpp` 和 `decoder5.cpp` 读取。候选均用 H2 的第 6 轮和 3/4 节点缩放。C8 标识 0xD685，C4 标识 0xD645。模型已经打包。`path5/work/H2_8.dat` 和 `H2_4.dat` 及原始浮点检查点 `H16_2_6.bin` 在同一目录中。如要在另一个新副本中从浮点检查点还原两个模型，使用 `python3 -B -c 'from five import compile5;compile5("restore5")'` 后执行 `path5/work/restore5`，再运行 `verify5.py` 验证两份文件完全相同。此操作会写出两个权值文件，请在副本中进行。
- 可从用户已有 NJ3-Q2 原宿主构建专用解码器，须保留原 567 实现、头文件、生成的 `build/vscode-r` 工程、静态库和对象。使用 `python3 -B path5/lab/build5.py /实际路径/e10-q2/HHI` 获得 `path5/work/Read05`。调用程序时以 `sir-d6` 为当前目录。在同一宿主和 GCC 版本上可把 D6_BUILD_PATH 指向原始 sir-d6 路径，映射二进制内的断言字符串。打包时已从独立解压目录重建并核对程序指纹。无完整生产编码器。
- `replay5.cpp` 计算常规、旁路和完整终止，读回时反转输入真值占位并检查恢复结果。`ctc5.py` 和 `proof5.py` 需要旧 HHI 存档、三阶段参考程序、冻结的顺序轨迹和原始流。`charge5.py` 和 `charge_ab.py` 只对 BVI 已选片源作冻结整数重放。`credit5.cpp` 和 `credit5.py` 复核名义和实际区间归因。`validate5.cpp`、`shadow.hpp` 给出独立逐坐标实现。正常统计复算无需再次运行这些采集与视频程序。
- `node5.py` 负责读取旧流并核对已存在的顺序轨迹。`nodelearn.hpp` 和 `switch.hpp` 为两批独立从头拟合的训练逻辑。对 H 组，在具备原输入的副本里编译 `gatetrain.cpp` 和 `gatescore.cpp`，执行 `path5/work/gatetrain 6`，再执行 `path5/work/gatescore select 6`。19 个源只用于拟合，4 个用于选型，6 个旧历史源冻结后复核。训练集和统计单位以主报告为准。
- `scope_context.md`、`context_hook.hpp`、`context_eval.cpp` 和 `try_ctx.py` 仅用于单独的上下文试算。它们不参与 Read05 构建。观察程序定位原输入时需要原有 BVI 清单、基础解码器源程序、VLCReader 对象及当前实验的节点轨迹。已附 8 点数值明细和校验。`ctx_summary.py` 只处理已存在的数据。主报告的 CTC 数值未加入上下文试算。
- 源视频以外的部分生成脚本也依赖本机历史工作区。请优先使用上述可独立运行的复算命令。总结果基于固定决策，未测试正式全帧或 RDO 反馈。'''
def kit():
 files=set()
 for d in [lab,root/'path2/lab',root/'path3/lab',root/'path4/lab',srcdir]:
  for f in d.iterdir():
   if f.suffix not in ['.hpp','.h','.py','.inc','.cpp','.md']or f.name.startswith(('publish','kit','archive')):continue
   if f.suffix=='.py'and d==root/'path2/lab'and f.name not in ['pack.py','streams.py']:continue
   files.add(f)
 files.update((p/'e10-q2/ledger').glob('*.py'))
 files.update((root/f).resolve()for f in json.loads((dist/'frozen.json').read_text())['files'])
 files.update(tb.glob('*.csv'));files.update(dist.glob('*.json'));files.update(dist.glob('*.md'));files.update(dist.glob('*.xlsx'))
 files.update([root/'SIR-D6.md',t/'cohort.csv',d5/'tables/targets.csv',wk/'Stage5VLC.cpp',wk/'TagNode.cpp',r0/'logs/example'])
 files.update(root/('path4/tables/verify_'+tag+'.csv')for tag in ['train','select','check'])
 for tag in ['path4/tables/bvi_bits.csv','path4/tables/ctc.csv','path4/tables/memory.csv','path4/release/SIR-D6-04.md','path3/release/SIR-D6-03.md','path2/release/SIR-D6-02.md','path3/work/Profile8.param','path3/work/Profile4.param','path4/work/PhaseReader.cpp','path2/tables/arithmetic.csv','path3/tables/Jtrain16.csv']:
  files.add(root/tag)
 files.update(root/'path2/work'/k for k in ['TagReader.cpp','StageBin.cpp','StageVLC.cpp'])
 files.update(work/(k+'.txt')for k in ['train','select','check'])
 files.update(work/(k+'.cpp')for k in ['BinDecoder','CABACReader','VLCReader'])
 files.update(wk.glob('N16_*_6.bin'));files.update(wk.glob('H16_*_6.bin'))
 out=dist/'SIR-D6-05-materials.zip'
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
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path5/lab:lab',D6_BUILD_PATH=str(root))
  for cmd in [['python3','-B','-c','from five import compile5;compile5("restore5");compile5("example5");compile5("replay5")'],['path5/work/restore5'],['path5/work/example5'],['python3','-B','path5/lab/verify5.py'],['python3','-B','path5/lab/build5.py',p/'e10-q2/HHI']]:
   subprocess.run(cmd,cwd=b,env=env,check=True)
  for tag in ['Read05','H2_4.dat','H2_8.dat']:assert sha(wk/tag)==sha(b/'path5/work'/tag),tag
  print('restored',sha(wk/'Read05'))
if __name__=='__main__':kit()
