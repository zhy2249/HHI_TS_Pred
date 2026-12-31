from sixteen import *
from compile16 import cl,getcases
import tempfile,zipfile
note=r'''# SIR-D6-16 概率合并、条件分组与验证

本轮报告、工作簿与冻结清单在 `sir-d6/path16/release`。使用前轮 Arc 的参数，保留相关基线与说明。包内有 BVI 分组二阶汇总量，不含原始视频、逐事件训练轨迹和实验码流。所附历史版本资料只用于复核。

## 从汇总量恢复本轮查表参数和源码

在解压目录使用以下命令。建议使用匹配的 Python、NumPy、GNU C++17 和 AVX2、BMI2 CPU。运行中的定点模型由冻结的字节及源代码指定，不依赖训练程序。

```bash
sha256sum --quiet -c SHA256SUMS
cd sir-d6
export PYTHONPATH=path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 path16/lab/restore16.py
python3 path16/lab/verify16.py
python3 -c 'from sixteen import build16; [build16(k,["-w"]) for k in ("arith16","replay16","match16")]'
path16/work/arith16
```

`restore16.py` 从 19 个拟合源的汇总统计、原条件和开发阶段已选族清单生成两套源表并对照哈希。`verify16.py` 使用已有数据复算曲线、统计以及同核时间。`compile16.py` 按掩码裁掉不需要的判断并生成源代码。`work/definition` 仅保留本轮涉及的原有方法片段供源表生成使用。此片段不单独编译。

## 链接原生解码器

需要与本轮一致的 NJ3-Q2 567 工程和已经编译的对象。请设置 HHI16 指向该工程的 HHI 目录。下列命令只构建研究原型。

```bash
python3 path15/lab/make15.py "$HHI16"
python3 path16/lab/make16.py Sum384 "$HHI16"
python3 path16/lab/make16.py Sum512 "$HHI16"
```

Read16Sum384 对应 0xD670，Read16Sum512 对应 0xD690。基线由原始 Current 与相应原流恢复。D6_BUILD_PATH 可用于复核原编译路径映射。实验原型识别自己版本，未提供通用正式视频编码器。

## 需要原实验数据的环节

- `observe16.py` 用于补采旧流，`gram16.cpp` 累积二阶量。`coordinate16.py`、`grid16.py`、`further16.py` 提供各组拟合方案，`choose16.py` 按开发信息生成族选择。`fit16.cpp`、`actual16.cpp`、`select16.cpp` 用于离线对照，阶段性结果已经保存在 tables。
- `replay16.cpp` 按已存在的编码路径写出并独立回读，`ctc16.py` 和 `proof16.py` 做原生复核，`time16.py` 同核交替计时。重放及解码需要工作区内的历史码流和缓存，不能仅凭材料包重新生成原视频测试。重新建立过程缓存时应核验文件身份，不能混用不同参数的临时目录。
'''
def subset():
 z=(cl/'E10Models.inl').read_text();rows=[]
 for name in ['additive','njThirty','nj3','qTwo']:
  b='unsigned State::'+name+'(';part=z.split(b,1)[1].split('default:',1)[0]
  rows.append(b+part[:part.index('  case ')])
  for q in re.finditer(r'  case (\d+):[^\n]*\n  \{\n(.*?)\n  \}',part,re.S):
   if int(q[1])in getcases(name)or(name=="additive" and q[1]=="0"):rows.append(q[0]+'\n')
  rows.append('  default: return raw;\n }\n}\n')
 f=work16/'definition/E10Models.inl';f.parent.mkdir(exist_ok=True);put(f,''.join(rows));return f
def kit():
 prior=pub15/'SIR-D6-15-materials.zip';out=pub16/'SIR-D6-16-materials.zip'
 assert sha(prior)=='6ff07a97c5ab7ec0cba5529349122f5488058c8afe4470c48777613039a381c6'
 bundle=[u for u in lab16.iterdir()if u.suffix in ('.md','.hpp','.py','.cpp','.inl')and not u.name.startswith(('publish','kit','archive'))]
 bundle+=[u for u in tb16.glob('*.csv') if 'removed'not in u.name]
 bundle+=[u for u in pub16.iterdir() if u.suffix in ('.md','.xlsx','.json')]
 bundle+=[work16/k for k in ['Sum384.model','Sum512.model','567.model','Z1.data','Z4.data']]
 bundle+=[work16/f'train{i}.gram'for i in range(20)]+[d5/'meta/teacher.txt',subset()]
 with zipfile.ZipFile(prior)as v,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  idx=[];names=set()
  def write(n,b):
   if n in names:
    assert hashlib.sha256(b).hexdigest()+'  '+n in idx;return
   z.writestr(n,b);names.add(n);idx.append(hashlib.sha256(b).hexdigest()+'  '+n)
  for f in sorted(bundle):
   assert f.is_file()and not f.is_symlink()and f.stat().st_size
   name=str(f.relative_to(p))
   if f.suffix in ('.csv','.cpp','.inc','.py','.hpp','.txt','.md','.json','.h','.inl'):
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY|\0',f.read_bytes()),f
   write(name,f.read_bytes())
  for n in v.namelist():
   if n!='SHA256SUMS':write('README15.md'if n=='README.md'else n,v.read(n))
  write('README.md',note.encode());z.writestr('SHA256SUMS','\n'.join(idx)+'\n')
 with out.open('rb')as f:os.fsync(f.fileno())
 print('archive',len(idx),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=work16)as tmp:
  a=Path(tmp)
  with zipfile.ZipFile(out)as z:assert z.testzip()is None;z.extractall(a)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=a,check=True)
  b=a/'sir-d6';env=dict(os.environ,PYTHONPATH='path16/lab:path15/lab:path14/lab:path13/lab:path12/lab:path11/lab:path10/lab:path9/lab:path8/lab:path7/lab:path6/lab:lab',D6_BUILD_PATH=str(root))
  regen=['lab/Sum384.inl','lab/Sum512.inl','work/Z1.data','work/Z4.data','work/Sum384.model','work/Sum512.model']
  for f in regen:(b/'path16'/f).unlink()
  host=p/'e10-q2/HHI'
  for cmd in [['python3','-B','path16/lab/restore16.py'],['python3','-B','path16/lab/verify16.py'],['python3','-B','-c','from sixteen import build16;[build16(k,["-w"])for k in ("arith16","replay16","match16")]'],['path16/work/arith16'],['python3','-B','path15/lab/make15.py',host],['python3','-B','path16/lab/make16.py','Sum384',host],['python3','-B','path16/lab/make16.py','Sum512',host]]:
   print('run',cmd[0:3],flush=True);subprocess.run(cmd,cwd=b,env=env,check=True)
  for f in regen+['work/Read16Sum384','work/Read16Sum512']:assert sha(r16/f)==sha(b/'path16'/f),f
  print('restored',sha(work16/'Read16Sum384'),sha(work16/'Read16Sum512'))
if __name__=='__main__':kit()
