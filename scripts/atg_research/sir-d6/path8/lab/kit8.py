from eight import *
import tempfile,zipfile
note=r'''# SIR-D6-08　带权条件投影与路径反馈

主报告、工作簿、模型冻结声明和程序清单位于 `sir-d6/path8/release`。保留此前的目标、冻结期目标及只作空白编辑的更新目标。包内不含视频、原始码流、逐事件轨迹、个人配置或可执行文件。

## 独立复算

解压后在全新目录执行，使用 Python 3.10 以上。标准库即可校验分组、有限分数算例、冻结模型、两种权值打包、动态对照、BVI 文件差额、逐片曲线、单点替换、计时中位数、消融、性价比和费用归因。这里核对已有记录，不是新一轮视频测试。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path8/lab:path7/lab:path6/lab:lab
python3 -B path8/lab/verify8.py
```

## 参数重建与编译

GCC、OpenMP 与 AVX2 环境下，在独立副本执行。

```bash
python3 -B -c 'from compress8 import *; [(work8/(k+".dat")).write_bytes(encode(v[0])[0]) for k,v in methods.items()];build8("replay8",["-w"])'
python3 -B path8/lab/verify8.py
python3 -B path8/lab/build8.py /实际路径/e10-q2/HHI
```

前两行可以在无宿主、无原视频的情况下执行。最后一项需要已有 567 实现、生成的 build/vscode-r 目录、静态库及对象。Read08 的当前目录为 sir-d6，模型身份为 0xD658 或 0xD688。编译时的 D6_BUILD_PATH 可映射源码路径到原构建路径来比较二进制。打包时已在独立解压副本中复建程序和参数。没有交付全功能视频编码器。

## 研究资料

- 角色及路径的实际预测与提交逻辑见 `compact8.hpp`、`engine8.hpp`、`route8.hpp`、`path7/lab/engine7.hpp`。编译后的入口由 `decoder8.cpp` 和 `build8.py` 生成。影子原 CABAC 慢窗口试算是独立程序，不在这两个正式原型里。
- 可直接从 `projections.csv` 和 `directions.bin` 恢复两个正式模型文件。`projection` 的角色 49 表示完整常规系数路径，键 22～25 读单项方向，26～29 读交互，0～21 为常规地址。`compress8.py` 检查活动区间的连续性及打包上限。
- 重新训练需要本地历史输入、GCC 和 NumPy。只在 BVI 的 train 及 select 轨迹运行。先编译并执行 `trace8 train`、`trace8 select` 和 `blank8 select`、`blank8 train`，再用 `joint8.py`、`joint8`、`allocate8.py` 取得普通地址的候选。用 `pairs8`、`python3 -B -c 'import factor8;factor8.matrix()'`、`lag8`、`factor8.py` 产生分解候选。把方向写入文件时执行 `python3 -B -c 'from subspace8 import *;(work8/"directions.bin").write_bytes(recover())'`。随后执行 `ortho8`、`subspace8.py`、`fit8`、`factors8.py`、`compress8.py` 与 `match8 select`。所有本地 C++ 文件可用 eight.build8 编译。诊断文件与原始轨迹是另外的数据依赖，未打包大型矩阵。
- `charge8.py`、`ctc8.py`、`proof8.py`、`time8.py`、`charge_sites.cpp` 及 `ablate8.cpp` 使用本地预先核验的 35 条 BVI 复核流、44 条 CTC 短窗及相应历史程序。源视频未重新编码。复算结果不需要恢复这些大文件。
- 只有第八阶段正式模型和表格包含在本轮统计中。原始快慢窗口不变，未进行全帧、服务器或 DQ8 任务。'''
def kit():
 files=set()
 for d in [lab]+[root/('path'+str(i)+'/lab')for i in range(2,9)]:
  for f in d.iterdir():
   if f.suffix not in ['.hpp','.h','.py','.inc','.cpp','.md']or f.name.startswith(('publish','kit','archive')):continue
   if f.suffix=='.py'and d not in [lab,lab8]and f.name not in ['pack.py','streams.py','six.py','seven.py']:continue
   if d==lab8 and f.name in ('port8.py','guard8.py'):continue
   files.add(f)
 files.update((p/'e10-q2/ledger').glob('*.py'))
 for path in [pub8/'frozen.json',r7/'frozen.json',dist/'frozen.json']:
  files.add(path);files.update((root/f).resolve() for f in json.loads(path.read_text())['files'])
 files.update(tb8.glob('*.csv'));files.update(pub8.glob('*.json'));files.update(pub8.glob('*.md'));files.update(pub8.glob('*.xlsx'))
 files.update([root/'SIR-D6.md',root/'SIR-D6-v2.md',root/'SIR-D6-v3.md',t/'cohort.csv',d5/'tables/targets.csv',d5/'tables/bv_points.csv',work8/'Stage8VLC.cpp',work8/'TagNode.cpp',d5/'meta/E10Probability.h',d5/'meta/teacher.txt',d5/'meta/family.h'])
 for tag in ['path7/tables/catalog.csv','path7/tables/bvi_bits.csv','path7/tables/ctc.csv','path7/tables/memory7.csv','path7/tables/ptfusion.csv','path7/release/SIR-D6-07.md','path6/release/SIR-D6-06.md','path5/release/SIR-D6-05.md','path5/release/SIR-D6-05-context.md','path4/release/SIR-D6-04.md','path3/release/SIR-D6-03.md','path2/release/SIR-D6-02.md','path2/tables/arithmetic.csv']:
  files.add(root/tag)
 files.update(work/(k+'.txt')for k in ['train','select','check'])
 files.update(root/'path2/work'/k for k in ['TagReader.cpp','StageBin.cpp','StageVLC.cpp'])
 files.update(work/(k+'.cpp')for k in ['BinDecoder','CABACReader','VLCReader'])
 files.update(work8/k for k in ['projections.bin','s8.bin','bits8.raw','project8.dat','plan8.map','plans8.bin','unified8.bin','fee.w','address8.f','relay8.f'])
 out=pub8/'SIR-D6-08-materials.zip'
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
 with tempfile.TemporaryDirectory(dir=work8) as temp:
  a=Path(temp)
  with zipfile.ZipFile(out) as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  for cmd in [['python3','-B','-c','from compress8 import *;[(work8/(k+".dat")).write_bytes(encode(v[0])[0])for k,v in methods.items()];build8("replay8",["-w"])'],['python3','-B','path8/lab/verify8.py'],['python3','-B','path8/lab/build8.py',p/'e10-q2/HHI']]:
   subprocess.run(cmd,cwd=b,env=env,check=True)
  for tag in ['Read08','Proj1.dat','Proj4.dat']:assert sha(work8/tag)==sha(b/'path8/work'/tag),tag
  print('restored',sha(work8/'Read08'))
 with out.open('rb')as h:os.fsync(h.fileno())
if __name__=='__main__':kit()
