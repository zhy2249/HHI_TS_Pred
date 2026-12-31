from twenty import *
import verify20,restore20,zipfile,tempfile,inspect
note=r'''# SIR-D6-20　条件信息能否由已有向量恢复

请先阅读 `sir-d6/path20/release/SIR-D6-20.md`，并对照工作簿。包内是已有 BVI 轨迹的统计、计算程序、原始参数、冻结的两个紧凑模型和离线计费结果。没有视频、码流或独立解码器。这一阶段未进行 CTC 或 BD-rate 测试。

## 从聚合矩阵重构参数

建议在匹配的 Linux、Python、NumPy、GNU C++17、OpenMP 和 AVX2 环境下运行。以下程序只需要材料包本身。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path20/lab:path19/lab:path18/lab:path17/lab:path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 path20/lab/restore20.py
python3 path20/lab/verify20.py
python3 -c 'from twenty import build20; [build20(k,["-w"]) for k in ("mass20","recover20","decompose20","trial20","fisher20","jointscore20","validate20")]'
```

`restore20.py` 从已保存的充分统计量重新求解投影、删减顺序和所有保留表的联合重估，恢复两份冻结模型并检查字节身份。`verify20.py` 使用已保存的开发与复核结果，检查载荷、分量分解和权值参数。`encode20.py` 复用既有打包规则，完整对照必须还原原始 Sum384.model。冻结模型用于研究，不可直接替换 Wave18 的权值文件并沿用原码流身份。

## 需外部原轨迹的程序

- `mass20.cpp` 产生当前与清零状态的统计量。`recover20.cpp` 从真实子流起点重算恢复分数，`decompose20.cpp` 形成表贡献与已有信息的联合二次型。
- `trial20.cpp` 测试线性补偿。`fisher20.cpp` 在完整 Wave18 上收集按地址聚合的梯度与曲率，`jointscore20.cpp` 对新的表进行验证。`validate20.cpp` 比较已选版本与已冻结对照。
- 重新运行这些 C++ 程序需要项目原始 BVI 历史输入、条件、节点、符号和地址轨迹。不要把 CTC 或其它来源混入拟合与选择。逐流聚合矩阵和全量展开矩阵可以从原轨迹重建，附包对它们做了无损压缩或只保留复算所需的总和。
'''
def kit():
 out=pub20/'SIR-D6-20-materials.zip'
 bundle=[f for f in lab20.iterdir()if f.suffix in ('.cpp','.h','.hpp','.py','.md')and not f.name.startswith(('publish','kit','archive','purge'))]
 bundle+=[v for v in tb20.glob('*.csv')if 'removed'not in v.name]
 bundle+=[f for f in pub20.iterdir()if f.suffix in ('.md','.json','.xlsx')]
 bundle+=[work20/q['name']for q in tab20('artifacts')]+[work20/'index.u16']
 bundle+=[t/'cohort.csv',pub18/'frozen.json',work18/'Wave18.bin',work18/'Gate18.bin',work16/'Z4.data',work16/'Z1.data',work16/'Sum384.model',w7/'Edge4.int',work8/'Proj4.dat',d5/'meta/teacher.txt',d5/'meta/E10Probability.h',d5/'meta/family.h']
 bundle+=[tb16/(k+'.csv')for k in ('ref_dictionary','ref_atoms','ref_tags','mixed_layout')]
 bundle+=[tb18/(k+'.csv')for k in ('verified_select','paths','bvi_bits')]
 for mod in list(sys.modules.values()):
  z=getattr(mod,'__file__',None)
  if z and z.startswith(str(root)) and z.endswith('.py')and 'kit20'not in z:bundle.append(Path(z))
 setup=['g++',*['-I'+str(root/f'path{i}/lab')for i in range(19,1,-1)],'-I'+str(lab),'-MM','-march=native','-std=c++17','-fopenmp']
 for a in lab20.glob('*.cpp'):
  files=subprocess.check_output([*setup,a],text=True).replace('\\\n',' ').split(':',1)[1].split()
  bundle.extend(Path(y).resolve()for y in files)
 entries=[]
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as arc:
  def add(name,u):
   assert '..'not in name.split('/')
   arc.writestr(name,u);entries.append(hashlib.sha256(u).hexdigest()+'  '+name)
  for f in sorted(set(bundle)):
   assert f.is_file()and not f.is_symlink()and f.stat().st_size
   data=f.read_bytes()
   if f.suffix in ('.md','.json','.txt','.hpp','.py','.csv','.h','.cpp','.inc'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',data),f
   add(str(f.relative_to(p)),data)
  add('README.md',note.encode());arc.writestr('SHA256SUMS','\n'.join(entries)+'\n')
 with out.open('rb')as f:os.fsync(f.fileno())
 print('compressed archive',len(entries),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work20)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=':'.join('path%d/lab'%k for k in range(20,5,-1))+':lab')
  dropped=['projection.bin','sparse.bin','realloc.bin','whole_12_B.model','bias_40_A.model']
  for f in dropped:(b/'path20/work'/f).unlink()
  for cmd in [['python3','-B','path20/lab/restore20.py'],['python3','-B','path20/lab/verify20.py'],['python3','-B','-c','from twenty import build20;[build20(k,["-w"]) for k in ("mass20","recover20","decompose20","trial20","fisher20","jointscore20","validate20")]']]:
   print('run',cmd[0:3],flush=True);subprocess.run(cmd,cwd=b,check=True,env=env)
  for k in dropped:assert sha(b/'path20/work'/k)==sha(work20/k)
  print('all recovered and compiled',len(dropped))
if __name__=='__main__':kit()
