from twentyone import *
from pathlib import Path
import tempfile,zipfile
import sparseprice20,restore21,verify21,package21,make21,terms21
note=r'''# SIR-D6-21　同一观察在当前概率与历史更新中的复用

报告、工作簿和冻结身份位于 `sir-d6/path21/release`。本包提供程序、紧凑模型、训练汇总统计、各候选的计费与验证明细。无视频、业务码流、逐事件原始轨迹或可执行文件。

## 无原视频复算

建议使用匹配的 Python、NumPy、GNU C++17、OpenMP、AVX2 和 BMI2。解压根目录运行以下命令。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path21/lab:path20/lab:path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 path21/lab/restore21.py
python3 path21/lab/verify21.py
python3 -c 'from twentyone import build21; [build21(k,["-w"]) for k in ("example21","replay21","paired21")]'
path21/work/example21
```

`restore21.py` 从输入及后向统计重建符号方向、整数线系数和受限仿射转移，利用有序路径统计决定训练幅度，生成全部紧凑参数和专用条件源码。`verify21.py` 复核训练分区、旧版等价性、两套实现的行指纹、组合、四点曲线和计时。`example21.cpp` 独立核对精确线表示和新状态更新。

## 原生研究解码器

另需本轮使用的 NJ3-Q2 567 工程，HHI21 指向其 HHI 目录，须有对应的参考构建和库。在同一终端运行以下命令。如果需要比较内嵌编译路径，可令 D6_BUILD_PATH 指向原来的 sir-d6 根目录。

```bash
python3 path21/lab/host21.py "$HHI21"
python3 path21/lab/make21.py "$HHI21"
python3 path21/lab/package21.py gen
python3 path21/lab/package21.py "$HHI21"
```

原型从解压所得的 sir-d6 根目录运行。ReadLine21 处理原 Wave18 语义。独立四版分别由 Read21Sum21、Read21Split21、Read21Thin21、Read21Share21 识别。不要在其它身份下使用改变过的模型。恢复 Current 时使用原程序与原始输入流。

## 重新收集训练统计需要的原始文件

- `measure21.cpp`、`transfer21.cpp` 和 `path21.cpp` 使用历史 BVI-DVC 有序输入、节点、符号及表地址轨迹。重新收集时须保持原来 77 条拟合流、25 条开发流和 35 条复核流的来源隔离。包内保留的是可供复算的聚合统计。
- `law21.cpp`、`experiment21.cpp` 对比标量与整数紧凑实现。`mix21.cpp` 评估基础表和更新方式的交叉。`seal21.py` 核验在复核及 CTC 之前确定的四套身份。`charge21.py` 对旧 BVI 流的固定路径重放进行封装计费。
- `ctc21.py`、`proof21.py` 和 `time21.py` 需要原工作区的 CTC 短窗和参考程序。不同层次的结果见报告。未运行新的模式搜索，未包含正式全帧或服务器作业。
'''
def kit():
 sent=set()
 def more(v):
  for f in v:sent.add(f.resolve())
 more([f for f in lab21.iterdir() if f.suffix in ('.cpp','.h','.hpp','.inl','.md','.py')and not f.name.startswith(('kit','publish','archive'))])
 more([v for v in tb21.glob('*.csv') if v.name!='packed.csv'and 'removed'not in v.name])
 more([v for v in pub21.iterdir()if v.suffix in ('.xlsx','.md','.json')])
 more(list(work21.glob('*.dyn'))+list(work21.glob('*.mom'))+list(work21.glob('*.gram')))
 more([work21/k for k in 'ctrl1.data ctrl9.data Reduced21.data Line21.bin signs.data tangent.base shared.ctrl law.ctrl grid.int'.split()])
 more([pub18/'frozen.json',pub20/'choices.json',root/'SIR-D6-v3.md',t/'cohort.csv',d5/'meta/role.txt',d5/'meta/teacher.txt',d5/'meta/family.h',d5/'meta/E10Probability.h'])
 more([work20/'sparse.bin',work20/'realloc.bin',work18/'Wave18.bin',work18/'Gate18.bin',work16/'Z4.data',work16/'Z1.data',work16/'definition/E10Models.inl',lab16/'Sum384.inl',w7/'Edge4.int',work8/'Proj4.dat'])
 more([work18/'Wave18/Stage18VLC.cpp',work16/'Sum384/Ctx.cpp',work15/'TagNode.cpp',root/'path2/work/StageBin.cpp'])
 more([lab18/v for v in ['decoder18.cpp','replay18.cpp','ctc18.py','charge18streams.py','pre18.py','proof18.py','time18.py','rd18.py','book18.py','style18.py']])
 more([tb20/(n+'.csv')for n in ['sparse','realloc','realloc_raw','gradient']])
 more([tb18/(n+'.csv')for n in ['verified_select','paths','bvi_bits','ctc','catalog','memory','precheck','cards']])
 more([tb16/(n+'.csv')for n in ['mixed_layout','ref_dictionary','ref_tags','ref_atoms']])
 more([p/'e10-q2/ledger'/f for f in ['ts_results_ledger.py','ts_predictor_naming.py','xlsm_table_fill.py','ts_fixed_analyze.py','ts_fixed_workbook_analysis.py']])
 for k in [lab]+[root/f'path{j}/lab'for j in range(2,21)]:
  more([w for w in k.iterdir()if w.suffix in ('.hpp','.h','.inc')])
 for mod in list(sys.modules.values()):
  x=getattr(mod,'__file__',None)
  if x and x.startswith(str(root))and x.endswith('.py')and 'kit21'not in x:more([Path(x)])
 out=pub21/'SIR-D6-21-materials.zip'
 from hashlib import sha256
 items=[]
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  def add(n,b):
   assert '..'not in n.split('/')
   z.writestr(n,b);items.append(sha256(b).hexdigest()+'  '+n)
  for f in sorted(sent):
   assert f.exists()and f.is_file()and f.stat().st_size,f
   b=f.read_bytes()
   if f.suffix in ('.hpp','.h','.csv','.inc','.md','.py','.cpp','.inl','.json','.txt'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',b),f
   add(str(f.relative_to(p)),b)
  add('README.md',note.encode());z.writestr('SHA256SUMS','\n'.join(items)+'\n')
 with out.open('rb')as f:os.fsync(f.fileno())
 print('archive',len(items),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work21)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,D6_BUILD_PATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join('path%d/lab'%k for k in range(21,5,-1))+':lab')
  regen=['work/'+x for x in 'ctrl1.data ctrl9.data Reduced21.data Line21.bin signs.data tangent.base shared.ctrl'.split()]+['lab/'+x for x in 'Contributions21.inl SmallSum21.inl SmallSplit21.inl readout21.cpp'.split()]
  for f in regen:(b/'path21'/f).unlink()
  host=p/'e10-q2/HHI'
  for cmd in [['python3','path21/lab/restore21.py'],['python3','path21/lab/verify21.py'],['python3','-c','from twentyone import build21;[build21(k,["-w"]) for k in ("example21","replay21","paired21")]'],['path21/work/example21'],['python3','path21/lab/host21.py',host],['python3','path21/lab/make21.py',host],['python3','path21/lab/package21.py','gen'],['python3','path21/lab/package21.py',host]]:
   print('run',cmd[0:2],flush=True);subprocess.run(cmd,cwd=b,env=env,check=True)
  for f in regen+['work/ReadLine21']+['work/Read21'+r['name']for r in tab21('cards')]:
   assert sha(r21/f)==sha(b/'path21'/f),f
  print('all five reader executables and models exactly matched')
if __name__=='__main__':kit()
