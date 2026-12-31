from native import *
import tempfile
def pack(zp,entries):
 assert len(set(x for x,y in entries))==len(entries)
 with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for k,f in entries:
   assert not Path(k).is_absolute()and'..'not in Path(k).parts
   z.write(f,k)
 with zipfile.ZipFile(zp)as z:assert not z.testzip()
 log('zip',zp.name,len(entries),zp.stat().st_size)
def trainkit():
 d0=release/'trainer'
 for s in ['lab','metadata','collector']:(d0/s).mkdir(exist_ok=True,parents=True)
 for n in ['fit.cpp','common.hpp','E10Probability.h']:shutil.copyfile(lab/n,d0/'lab'/n)
 for n in ['bvi.list','dict.h']:shutil.copyfile(meta/n,d0/'metadata'/n)
 for n in ['bvi.csv','fields.csv','final_training.csv','trained_tables.csv','design.csv']:shutil.copyfile(tables/n,d0/'metadata'/n)
 shutil.copyfile(lab/'reproduce.py',d0/'reproduce.py')
 shutil.copyfile(proj/'COPYING',d0/'COPYING')
 # Keep the original observation layout. All unmodified sources come from NJ2-HHI.
 for q in (proj/'source').rglob('*'):
  if not q.is_file():continue
  path=q.relative_to(proj);r=origin/path
  if q.name in ('E10Models.inl','VLCReader.cpp','BinDecoder.cpp','Contexts.cpp')and q.parent.name in ('CommonLib','DecoderLib'):
   r=L/'work/compile'/q.name
  if sha(q)!=sha(r):
   f=d0/'collector'/path;f.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r,f)
 put(d0/'README.md',"""# NJ2 复现训练 · M30 和 M34

该工具按本轮冻结实验清单复现两个模型，便于审计从零训练、地址筛选与输出量化。运行需要 Linux、C++17 和 Python 3.10 或更新版本。入口不依赖训练服务。普通编解码器不链接训练代码。先将本包解压到独立目录，原有模型和工程不要覆盖。

### 使用 NJ1 已有的 137 组 n1.dat

```bash
python3 -B reproduce.py --traces /path/to/NJ1/work --out /path/to/new-result
```

输入按 case 分子目录。脚本核对每个文件的 SHA-256。输入格式为每条 92 字节，小端序两个 uint16_t 存储上下文加 2048 倍真值和基础概率行，随后三个 uint16_t 保存旧 A/B/C 行，最后 82 字节是各表地址。255 表示不启用。训练读取原始上下文、真值、基础行及地址，不读取旧预测行作为监督。字段映射见 metadata/fields.csv。

### 从相同 BVI-DVC Current 码流重新采集

```bash
python3 -B reproduce.py --streams /path/to/bvi-streams --hhi /path/to/NJ2/HHI --out /path/to/new-result --jobs 3 --capture-check
```

--hhi 应指向另附 NJ2-HHI.zip 解压出的 HHI。脚本建立临时副本，覆盖 collector/ 内的参考采集文件，只在副本中构建读取程序，核验首条流。去掉 --capture-check 可执行完整采集和训练。输出目录须在输入工程外。输入文件名应与 metadata/bvi.csv 的 case 完全对应，扩展名为 .bin。请使用对应的重训练 Current 码流。未附视频、轨迹或码流。不能用新方案码流替代 Current。collector 只能用于数据采集，不要合入常规编解码工程。

### 模型文件

按 manifest 顺序在 23 个片源上从零选择地址字典。随后按已锁定的分配在全部 29 个源上从零拟合。两个模型共用同一份有序候选字典，各自重估权值和方向。先后输出 S05、K06、S09、K10。每个文本模型首行为物理表数，逐行依次为地址函数编号、三个任务系数、步长、零点和 64 个四位权值。首项只有第一个系数生效。M30 和 M34 的 .txt 合并两部分。.inl 是各模型的紧凑权值数据，具体地址、任务符号和折入偏置的调用已集成至 NJ2 工程。单独的 .inl 不能代替整份 E10Models.inl。

默认按本轮精确哈希验收。训练过程使用浮点运算，跨编译器、处理器或库版本可能出现分歧，解码规则为整数。该入口专门用于相同数据和相同模型的复算，不包含自定义数据、架构搜索接口或自动修改正式工程。
""".replace('`',chr(96)))
def codec():
 dr=root/'work/release';dr.mkdir(exist_ok=True)
 msg="""# NJ2　预算约束多任务划分预测

本工程内置实验权值，无需外部参数、环境变量或训练器。训练工具单独交付。按项目原 COPYING 使用。请保留 NJ1 和以前版本的独立目录。

## 编译和选择

只改 `source/Lib/CommonLib/TypeDef.h` 中 `JVET_BJUT_NJ2_MODE` 的数字。`CABAC_RETRAINED_INIT` 保持 1。模式独立于 NJ1。切换后重新构建。

```bash
make -j
```

可以使用 `HHI_JOBS=4 make -j` 控制编译内存。程序位于 bin/release/。NJ2-modes.csv 每行一种实际编码身份，NJ2-aliases.csv 为逻辑名称和共享模式的映射。

| 模式 | 作用 |
|---|---|
| 0 | 恢复重训练 Current |
| 1、2、3 | 原组三完整 N1、上一轮 H、上一轮 Pr |
| 4～9 | 首项取 26、28、30、32、34、36 张，后三项共享剩余表 |
| 6 | M30，30＋26，0xE406 |
| 8 | M34，34＋22，默认，0xE408 |
| 11、12、13 | 同字典，同向共享、独占分配和只开关 |
| 14、15 | 可重选地址的独占分配与同向共享 |
| 20 | PrM，保留上一轮 U6，后三项改为 M30 的共同字典 |
| 116、148 | 仅后三项，分别是 M30、M34 |

默认 8 只开启 N1。需要全联合时，按 aliases 查 M34-Full 或 M30-Full。minus1 只关是否划分。1、2、3、4 子项依次为是否划分、四叉划分、方向、二叉与三叉。相同集合复用相同模式，Signed 就是 M30。修改权值或规则后须使用新标识。非零解码器读取本轮各模式及 Current。既有 R、H、Pr 的码流保持其标识，旧程序会拒绝新身份。实验码流只适用于匹配的软件。

## 基本验证

```bash
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/BQMall.cfg -i /path/to/BQMall.yuv -fs 64 -f 32 -q 32 -o enc.yuv -b test.bin --SEIDecodedPictureHash=1 --OutputBitDepth=10
bin/release/DecoderApp -b test.bin -o dec.yuv --SEIDecodedPictureHash=1 --OutputBitDepth=10 --UpscaledOutput=2
cmp enc.yuv dec.yuv
```

RA 配置为 cfg/encoder_randomaccess_nx2High.cfg。窗口、帧内周期、QP 及源标识见试验数据包。实际性能取固定决策整数重放，原生小样用于正确性验证。本轮没有正式全帧试验。
"""
 put(dr/'NJ2.md',msg.replace('`',chr(96)))
 base0=L/'HHI';full=[];src0=[];proof=[]
 for f in sorted(proj.rglob('*')):
  if not f.is_file():continue
  rel=f.relative_to(proj);k=str(rel)
  if rel.parts[0]in ('bin','lib','build') or 'keystore'in rel.parts or any(s.startswith('.git')for s in rel.parts):continue
  if f.suffix.lower()in ('.key','.der','.crt','.enc','.yuv','.a','.o','.pyc','.bin','.log','.exe','.pem'):continue
  full.append(('HHI/'+k,f))
  if rel.parts[0]=='source':
   src0.append((k,f));proof.append(dict(file=k,bytes=f.stat().st_size,original=sha(base0/k),delivered=sha(f)))
 assert {n for n,q in src0}=={str(q.relative_to(base0))for q in (base0/'source').rglob('*')if q.is_file()}
 write(tables/'files.csv',proof);write(tables/'changes.csv',[t for t in proof if t['original']!=t['delivered']])
 full.append(('HHI/NJ2.md',dr/'NJ2.md'))
 pack(release/'source.zip',src0);pack(release/'NJ2-HHI.zip',full)
 kit=release/'trainer'
 pack(release/'NJ2-training.zip',[(str(q.relative_to(kit)),q)for q in sorted(kit.rglob('*')) if q.is_file()])
 write(tables/'packages.csv',[dict(name=f.name,bytes=f.stat().st_size,sha256=sha(f))for f in [release/k for k in ('source.zip','NJ2-HHI.zip','NJ2-training.zip')]])
def capture_check():
 dr=release/'trainer';out=root/'work/repeated'
 test=next(iter(get('bvi')));k=test['case']
 tmp=root/'work/one';tmp.mkdir(exist_ok=True)
 f=tmp/(k+'.bin')
 if not f.exists():f.symlink_to(W0[k]['file'])
 subprocess.run([sys.executable,'-B',dr/'reproduce.py','--streams',tmp,'--hhi',proj,'--out',out,'--jobs','4','--capture-check'],check=True)
 assert sha(out/'traces'/k/'n1.dat')==test['data']
 result=[dict(sample=k,source=sha(f),data=sha(out/'traces'/k/'n1.dat'),matched=1)]
 write(tables/'collector_check.csv',result)
def train_check():
 dr=release/'trainer';out=root/'work/repeated'
 subprocess.run([sys.executable,'-B',dr/'reproduce.py','--traces',L/'work','--out',out],check=True)
 r=[]
 for k in ['preS','preJ','S05','S09','K06','K10']:
  assert sha(out/k)==sha(models/k)
  r.append(dict(model=k,original=sha(models/k),repeat=sha(out/k)))
 write(tables/'repeat.csv',r)
def smoke():
 with tempfile.TemporaryDirectory(dir=root/'work')as td:
  dr=Path(td)/'HHI'
  with zipfile.ZipFile(release/'NJ2-HHI.zip')as z:z.extractall(td)
  with zipfile.ZipFile(release/'source.zip')as z:
   assert all(sha(dr/q['file'])==hashlib.sha256(z.read(q['file'])).hexdigest()==q['delivered']for q in get('files'))
  run(['cmake','--preset','vscode-r','-G','Unix Makefiles','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],dr,'configure')
  def check(key):
   lib,stem=key.split('/');sc='App'if lib=='EncoderApp'else'Lib'
   flags=dr/'build/vscode-r/source'/sc/lib/'CMakeFiles'/(lib+'.dir')/'flags.make';args=sum([shlex.split(t.split(' = ')[1])for t in flags.read_text().splitlines()if t.startswith('CXX_')],[])
   cpp=dr/'source'/sc/lib/(stem+'.cpp')
   z=run(['g++',*args,'-fsyntax-only','-DJVET_BJUT_NJ2_MODE=0',cpp],root/'work/off',stem)
   return dict(file=str(cpp.relative_to(dr)),macro=0,test='syntax',status=z['status'])
  with cf.ThreadPoolExecutor(2)as w:a=list(w.map(check,'EncoderApp/encmain EncoderLib/EncLib EncoderLib/BinEncoder EncoderLib/CABACWriter EncoderLib/VLCWriter DecoderLib/BinDecoder DecoderLib/CABACReader DecoderLib/VLCReader CommonLib/Contexts CommonLib/ContextModelling'.split()))
  write(tables/'off.csv',a)
if __name__=='__main__':
 if 'pack'in sys.argv:trainkit();codec();smoke()
 if 'train'in sys.argv:train_check()
 if 'sample'in sys.argv:capture_check()
