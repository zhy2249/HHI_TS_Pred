from common import *
import zipfile,tempfile,shutil
def storeall():
 archive=dist/'SIR-D6-02-materials.zip'
 files=set()
 for a in [lab,srcdir]:
  for f in a.iterdir():
   if f.suffix in ['.cpp','.hpp','.py','.h','.inc','.md']and f.stem not in ['archive','kit','publish','publish2']:files.add(f)
 files.update(tb.glob('*.csv'))
 files.update([dist/v for v in ('frozen.json','matrix.json','SIR-D6-02.md','SIR-D6-02.xlsx')])
 files.update([root/'SIR-D6.md',release/'freeze.json',t/'cohort.csv',d5/'meta/E10Probability.h',d5/'tables/targets.csv',d5/'tables/quality.csv',d5/'tables/panel.csv',d5/'tables/sources.csv'])
 for f in json.loads((dist/'frozen.json').read_text())['basis']:
  if f!='path2/work/qscore':files.add(root/f)
 files.update([wk/(a+'.cpp')for a in ['StageBin','TagReader','StageVLC']])
 files.update([work/v for v in ['select.txt','check.txt','train.txt']])
 files.update((p/'e10-q2/ledger').glob('*.py'))
 for k in ['train','select','check']:files.add(t/('aux_'+k+'.csv'))
 txt='''# SIR-D6-02 结果复核和研究代码

在解压根目录先运行 `sha256sum -c SHA256SUMS --quiet`，再进入 sir-d6 目录。以下所有命令的当前目录均为 sir-d6。主报告和工作簿放在 path2/release/。

## 独立结果复算

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=path2/lab:lab python3 path2/lab/tables_verify.py
```

可用 Python 3 标准库核对文件身份、BVI 筛选及复核、220 条短流记录、CTC 逐点汇总、各分量 BD-rate、逐 QP 替换及 180 次解码计时。该过程不重复运行视频编解码，也不把派生记录当作新的逐帧哈希验证。检查器使用同包 e10-q2/ledger 中的项目计量代码。若要重新生成工作簿，在副本上使用 `PYTHONPATH=path2/lab:lab python3 path2/lab/reportbook.py`。

## 代码与工作条件

- Flux8 使用 path2/work/Flux_8.dat，Mix4 使用 path2/work/Mix_4.dat。两者的权值指纹、读出尺度及同预算对照由 path2/release/frozen.json 冻结。矩阵和程序身份见 matrix.json。压紧文件本身不带头部，不可脱离版本使用。
- 标量预测、AVX2 预测和仿射写入见 path2/lab/contrast.hpp，S16 的基础键构造与整数代码在 lab/ 下。当前解码原型按单个活跃子流和真实调用位置实现，未提供通用配置开关。支持的临时身份为 0xD638 和 0xD634，基线使用原 Current 程序。原始宿主源码未被覆盖。
- 专用解码器依赖原 NJ3-Q2 的 e10-q2/HHI 构建副本，含 build/vscode-r、原 567 模型和静态库。具有相同宿主、GCC 11 和 AVX2 时可用 `PYTHONPATH=path2/lab:lab python3 path2/lab/rebuild.py /实际路径/e10-q2/HHI` 在本副本的 path2/work/rebuild/ 下重新生成 ReadD6。模型使用工作目录下的相对路径，执行时仍使用 sir-d6 作为当前目录。编译不会自动运行视频。可执行文件的断言和诊断信息包含源码路径。追求相同二进制指纹时，将 D6_BUILD_PATH 设为原构建中 sir-d6 目录的绝对路径，让 GCC 以 -ffile-prefix-map 重现该路径。普通编译可不设置。
- 浮点研究代码在 path2/lab/ 下。wtrain 等训练程序与 combo.hpp 分别重现条件写入和联合对照。frozen.json 中的数值对照是已冻结的第 4、6 轮输出。path2/lab/integer.cpp 计算 BVI 实际整数费用，window.cpp 是限定 CTC 候选的版本。对称读出固定标签并逐事件核对，完整 CTC 新码流另经原生解码器核验。所有试验应在新副本中进行。
- 重新获得逐事件结果需要原工程、真实数据、历史文件名映射、各阶段有序轨迹、采集器和基线程序。包内不含原始视频、码流、重建视频、大型逐事件轨迹、私人路径清单或编译产物，不提供生产版编码器。保留的运行脚本用于查阅当时步骤，需要相应的本地归档和独立运行授权。
'''.replace('`',chr(96))
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as book:
  rows=[]
  for src in sorted(files):
   rel=str(src.relative_to(p));assert src.is_file()
   if src.suffix in ['.py','.md','.csv','.cpp','.h','.hpp','.inc','.json','.txt']:
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY',src.read_bytes()),src
   book.write(src,rel);rows.append(sha(src)+'  '+rel)
  rows.append(hashlib.sha256(txt.encode()).hexdigest()+'  README.md')
  book.writestr('README.md',txt);book.writestr('SHA256SUMS','\n'.join(rows)+'\n')
 with tempfile.TemporaryDirectory(dir=wk)as tmp:
  with zipfile.ZipFile(archive)as b:assert b.testzip()is None;b.extractall(tmp)
  subprocess.run(['sha256sum','-c','SHA256SUMS','--quiet'],cwd=tmp,check=True)
  dst=Path(tmp)/'sir-d6';env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONPATH='path2/lab:lab',PYTHONDONTWRITEBYTECODE='1')
  for name in ['tables_verify.py','reportbook.py']:
   subprocess.run(['python3','path2/lab/'+name],cwd=dst,env=env,check=True)
  subprocess.run(['python3','path2/lab/rebuild.py',p/'e10-q2/HHI'],cwd=dst,env=env,check=True)
  src=dst/'path2/work/rebuild';parts=['kernel.o','TagReader.o','StageVLC.o','StageBin.o','ReadD6']
  print('byte equal to measured build',[(n,sha(src/n)==sha(wk/n))for n in parts])
  for item in ['window','ctrain','qscore']:
   subprocess.run(['g++','-std=c++17','-fopenmp','-march=native','-Ilab','-fsyntax-only','path2/lab/'+item+'.cpp'],cwd=dst,check=True)
 put(dist/'SHA256SUMS',''.join(sha(f)+'  '+f.name+'\n'for f in sorted(dist.iterdir())if f.name!='SHA256SUMS'))
 for f in dist.iterdir():
  with f.open('rb')as fd:os.fsync(fd.fileno())
 print(len(files),archive.stat().st_size,sha(archive))
if __name__=='__main__':storeall()
