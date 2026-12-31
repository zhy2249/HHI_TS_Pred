from data import *
import zipfile,tempfile
def kit():
 files={}
 def link(path):
  files[path]=str(path.relative_to(p))
 for path in sorted(lab.iterdir()):
  if path.suffix in ['.hpp','.cpp','.py']and path.stem not in ['publish','kit']:link(path)
 for path in sorted(t.glob('*.csv')):
  if not path.name.startswith('partial_'):link(path)
 for path in sorted((root/'notes').glob('0?.md')):link(path)
 for path in [root/'SIR-D6.md',release/'SIR-D6-01.md',release/'SIR-D6-01.xlsx',release/'freeze.json',release/'four.d6',release/'shift.d6',d5/'meta/E10Probability.h',d5/'meta/teacher.txt',d5/'tables/targets.csv',d5/'tables/bv_development.csv',d5/'tables/bv_full.csv']:link(path)
 for file in ['S16_0_3.bin','S16_0_4.bin','S16_1_4.bin','S16_2_4.bin','four.q16','shift.q16','block.q16','byte.q16','train.txt','select.txt','check.txt']:link(work/file)
 f=release/'SIR-D6-01-materials.zip'
 s='''# SIR-D6-01 复核包

先进入解压后的 sir-d6 目录。release 内为说明、四位和八位压紧文件与冻结清单。两套数值原型均未分配正式码流标识。没有封装实验编解码器。不要把文件名当成正式 HHI 宏。

## 不需要原始视频和码流的复核

在解压根目录运行 `sha256sum -c SHA256SUMS --quiet`。再进入 sir-d6 执行以下命令。Python 仅使用标准库。

```bash
python3 -B lab/prove.py
python3 -B lab/contribute.py check
python3 -B lab/quant.py check
python3 -B lab/speedpoints.py
```

repro 校验读取所有原始计费派生表、冻结参数和逐流的数值一致性记录。编译示例用 Linux x86-64、GCC 11、C++17。`g++ -std=c++17 -O3 -march=native lab/verify.cpp -o work/verify` 用于生成标量参考。AVX2 需要对应 CPU。离开当前目录的相对引用使用包内 sir-d5 中的概率头和旧计费记录。

## 有本地研究归档时

逐事件验证需要已有数值轨迹。两种流都按三位序号对齐，指纹见 tables/cohort.csv 和 tables/aux_*.csv。分别恢复到 ../sir-d5/bvi/编号/sample.rich 与 work/bvi/编号/fields.bin。运行下列命令只读数值轨迹，重新生成工作文件，应在新解压副本中进行。

```bash
g++ -std=c++17 -O3 -march=native lab/verify.cpp -o work/verify
g++ -std=c++17 -O3 -march=native lab/held.cpp -o work/held
g++ -std=c++17 -O3 -march=native lab/equiv.cpp -o work/equiv
work/verify
work/held
work/equiv
python3 -B lab/prove.py
```

训练入口是 lab/afftrain.cpp，使用 -fopenmp 编译，参数 4 表示四轮。lab/affscore.cpp 的参数为 select 4。先完成拟合选型，再用 lab/fix.cpp 的 select 及 check 模式分别导出、复读整数模型。lab/attribute.cpp 参数为 select 或 check。浮点重新训练依赖编译器与平台，可与包内冻结值作差异核对。

补采脚本 collect.py、batch.py 与 sealed.py 依赖本机原有 e10-q2/HHI 宿主、原 137 条 BVI-DVC Current 流、源清单和旧有序轨迹。内核计时还需原 A4 预测目标文件与额外地址。此包没有原始素材、第三方二进制或上述宿主。运行普通结果复核不执行视频编解码或补采，不自动触发正式实验。
'''.replace('`',chr(96)).replace('repro 校验','结果校验')
 with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  dig=[]
  for source,key in files.items():
   if source.suffix in ('.csv','.py','.md','.hpp','.cpp','.txt','.json'):
    assert not re.search(rb'/home/zhy|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY',source.read_bytes()),key
   z.write(source,key);dig.append(sha(source)+'  '+key)
  z.writestr('README.md',s);dig.append(hashlib.sha256(s.encode()).hexdigest()+'  README.md')
  z.writestr('SHA256SUMS','\n'.join(dig)+'\n')
 with tempfile.TemporaryDirectory(dir=work)as tmp:
  with zipfile.ZipFile(f)as z:assert z.testzip()is None;z.extractall(tmp)
  subprocess.run(['sha256sum','-c','SHA256SUMS','--quiet'],cwd=tmp,check=True)
  d=Path(tmp)/'sir-d6'
  subprocess.run([sys.executable,'-B','lab/prove.py'],cwd=d,check=True)
  for nm in ['afftrain','fix','equiv']:
   subprocess.run(['g++','-std=c++17','-O3','-fopenmp','-march=native',d/'lab'/(nm+'.cpp'),'-o',d/'work'/nm],cwd=d,check=True)
 put(release/'SHA256SUMS',''.join(sha(path)+'  '+path.name+'\n'for path in sorted(release.iterdir())if path.name!='SHA256SUMS'))
 print(f.stat().st_size,sha(f))
if __name__=='__main__':kit()
