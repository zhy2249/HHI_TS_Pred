from seven import *
import tempfile,zipfile
note=r'''# SIR-D6-07　Edge4

主报告、工作簿、冻结与程序清单在 `sir-d6/path7/release`。上一阶段的主要推导保留在 `sir-d6/path6/release`。没有原视频、原始码流、逐事件记录、可执行文件或个人配置。

## 无视频复算

在独立解压目录中执行，需 Python 3.10 以上。下述验证从汇总前的记录重算，检查每个源的分组、输入指纹、全部直接曲线、单点替换、原生计时、中间费用和 637 B 的整数权值。它无法替代原始视频流解码。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path7/lab:path6/lab:lab
python3 -B path7/lab/verify7.py
python3 -B -c 'import audit7; print(audit7.fixture())'
```

## 还原及工程原型

在单独的解压副本中执行下列命令。还原自已拟合参数，不重新训练。编译需 GCC、AVX2、OpenMP。

```bash
python3 -B -c 'from seven import *; import audit7; (w7/"Edge4.int").write_bytes(audit7.recover());build7("replay7",["-w"])'
python3 -B path7/lab/verify7.py
python3 -B path7/lab/build7.py /实际路径/e10-q2/HHI
```

最后一条需要已有 567 的 NJ3-Q2 宿主、生成的 build/vscode-r 目录、静态库和对象。Read07 的工作目录为 sir-d6。编译时可以用 D6_BUILD_PATH 映射目录到原构建路径以复核二进制指纹。发布前从解压副本在既有宿主上已经完成这一验证。此程序为已有短窗的独立解码原型。支持宽度按 2,048 及预留槽分配，按单路子流和本轮色度格式验证。没有提供全工程视频编码器。

## 有本机历史数据时

- `links7.hpp`、`collect7.cpp` 用 BVI 的 19 个拟合源和 4 个开发源恢复 Fold16 基线及因果节点关系。`gram7.cpp`、`fit7.py`、`eval7.cpp`、`read7.py` 进行单个来源的检验。先依次运行 collect7 train、collect7 select、gram7、fit7.py、eval7、fit7.py stats、read7.py。Python 离线拟合还需 NumPy。work 目录应可写，原始输入路径按历史程序保持。
- `pool7q.py` 生成共享源参数。`mom7.cpp` 重新按整数输入统计曲率，再用 `pool7q.py solve`、`score7q.cpp` 和 `joint7.py q` 计算多种输出。`pool7.py` 与 `score7.cpp` 为固定移位对照。`front7.cpp` 选取四维共用读出并生成 637 B 权值，`sweep7.cpp` 验证不同接入方式。最终预测只用 `engine7.hpp`、`body7.hpp`、`fusion7.hpp` 和历史实现头文件。原始矩阵可在有输入时复算，没有把大矩阵作为部署权值。
- `charge7.py`、`ctc7.py`、`proof7.py`、`cost7.cpp` 和 `time7.py` 需要原有旧流、全部输入、宿主程序和历史存档。重放使用原决策，原生解码独立核验每一帧，计时取原六点。只有实际部署的权值、汇总前的数值表和必需的代码被打包，无需为复算运行解码或训练程序。
- 原始 567、C8、Fold16 的既有条件仍有效。Edge4 不新增参考图读取，依赖当前图像的邻接语法。原 CABAC 慢窗口反馈是之前的单独试算。没有启动全帧、服务器或 DQ8 测试。'''
def kit():
 files=set()
 for d in [lab]+[root/('path'+str(i)+'/lab')for i in range(2,8)]:
  for f in d.iterdir():
   if f.suffix not in ['.hpp','.h','.py','.inc','.cpp','.md']or f.name.startswith(('publish','kit','archive')):continue
   if f.suffix=='.py'and d not in [lab,src7]and f.name not in ['pack.py','streams.py','six.py']:continue
   if d==src7 and f.name in ('port7.py','sanity7.py'):continue
   files.add(f)
 files.update((p/'e10-q2/ledger').glob('*.py'))
 for path in [r7/'frozen.json',dist/'frozen.json']:
  files.update((root/f).resolve() for f in json.loads(path.read_text())['files'])
 files.update(db.glob('*.csv'));files.update(r7.glob('*.json'));files.update(r7.glob('*.md'));files.update(r7.glob('*.xlsx'))
 files.update([root/'SIR-D6.md',t/'cohort.csv',d5/'tables/targets.csv',w7/'Stage7VLC.cpp',w7/'TagNode.cpp',d5/'meta/E10Probability.h'])
 for tag in ['path6/tables/catalog.csv','path6/tables/bvi_bits.csv','path6/tables/ctc.csv','path6/tables/verify_select.csv','path6/tables/verify_train.csv','path6/release/SIR-D6-06.md','path5/release/SIR-D6-05.md','path5/release/SIR-D6-05-context.md','path4/release/SIR-D6-04.md','path3/release/SIR-D6-03.md','path2/release/SIR-D6-02.md','path2/tables/arithmetic.csv']:
  files.add(root/tag)
 files.update(work/(k+'.txt')for k in ['train','select','check'])
 files.update(root/'path2/work'/k for k in ['TagReader.cpp','StageBin.cpp','StageVLC.cpp'])
 files.update(work/(k+'.cpp')for k in ['BinDecoder','CABACReader','VLCReader'])
 out=r7/'SIR-D6-07-materials.zip'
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
 with tempfile.TemporaryDirectory(dir=w7) as temp:
  a=Path(temp)
  with zipfile.ZipFile(out) as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  for cmd in [['python3','-B','-c','from seven import *; import audit7; (w7/"Edge4.int").write_bytes(audit7.recover());build7("replay7",["-w"])'],['python3','-B','path7/lab/verify7.py'],['python3','-B','path7/lab/build7.py',p/'e10-q2/HHI']]:
   subprocess.run(cmd,cwd=b,env=env,check=True)
  for tag in ['Read07','Edge4.int']:assert sha(w7/tag)==sha(b/'path7/work'/tag),tag
  print('restored',sha(w7/'Read07'))
 with out.open('rb')as h:os.fsync(h.fileno())
if __name__=='__main__':kit()
