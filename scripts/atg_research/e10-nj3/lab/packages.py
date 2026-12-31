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
 for n in ['fit.cpp','core3.hpp','dataset.inc','E10Probability.h']:shutil.copyfile(lab/n,d0/'lab'/n)
 for n in ['data.h']+[f'bvi{i}.list'for i in range(2,7)]:shutil.copyfile(meta/n,d0/'metadata'/n)
 for n in ['bvi.csv','addresses.csv','locked.csv','develop.csv']:shutil.copyfile(tables/n,d0/'metadata'/n)
 shutil.copyfile(lab/'reproduce.py',d0/'reproduce.py')
 shutil.copyfile(proj/'COPYING',d0/'COPYING')
 vv=idx(get('bvi'),'case','family','part')
 inputs=[dict(case=k,source=v['source'],seed=int((raw(k)/'training.seed').read_text()),**{f'g{g}':vv[k,str(g),'0']['sha']for g in groups}) for k,v in prior.items()]
 stages=[rd(models/(s['model']+'.json'))for s in get('repeat')]
 assert len(stages)==10 and len(inputs)==137
 write(d0/'metadata/input.csv',inputs);write(d0/'metadata/protocol.csv',stages)
 for q in (proj/'source').rglob('*'):
  if not q.is_file():continue
  path=q.relative_to(proj);r=origin/path
  if q.name in ('E10Models.inl','VLCReader.cpp','BinDecoder.cpp','Contexts.cpp')and q.parent.name in ('CommonLib','DecoderLib'):r=root/'work/observe'/q.name
  if sha(q)!=sha(r):
   f=d0/'collector'/path;f.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r,f)
 put(d0/'README.md',"""# NJ3 训练复现　N2～N6 的 S 方案

此处复现本轮五套冻结的地址选择、系数分配和定点权值。训练端需要 Linux、g++ C++17、Python 3.10 以上和对应输入。输入由 metadata/input.csv 的 SHA-256 锁定。原始视频、轨迹及码流未附。普通编解码无需运行本工具。

## 从已有 NJ3 轨迹训练

```bash
python3 -B reproduce.py --traces /path/to/e10-nj3/raw --out /path/to/repeat
```

每条码流各一目录，名称取 input.csv 的 case。目录中使用 g2.dat 至 g6.dat，前 8 字节包括小端 16 位的上下文号加 2048 倍真值、Current 行、R1 行，以及两个单字节的零基任务号与有效性标志。每行随后有 61、45、72、57、142 个单字节地址，具体数量按所属家族选取。旧 R1 行只用于核对。运行参数 `--family 5` 可只重训 N5。程序先校验整组轨迹。

## 从相同的重训练 Current 码流采集

```bash
python3 -B reproduce.py --streams /path/to/bvi --hhi /path/to/NJ3/HHI --out /path/to/repeat --capture-check --jobs 3
```

将 137 条流按 case 命名为 .bin 文件放在同一目录。--hhi 指向 NJ3-HHI.zip 内 HHI 根目录。脚本在单独临时副本中覆盖 collector 的采集代码，编译 DecoderApp，根据 training.seed 重建各子任务的抽样。保留 --capture-check 只核验第一条流。去掉它才会按清单采集和训练。输出须在工程外。collector 仅供本轮 Current 采集，禁止混入实验解码程序。

## 结果

metadata/protocol.csv 按依赖顺序列出五组 S 选址及重拟合。每组先用 23 源选址，开发集 6 源用于锁定方案，重拟合时对全部 29 源从中性权值起步。复现入口重建已经锁定的方案，省去无关的开发候选。逐行文本模型首行为家族号、短路径表数、单元位宽和总表数，随后为候选地址号、4 个任务系数、步长、零点和 64 个定点值。低于 4 个子任务时多余系数为 0。地址定义及表格序号见 metadata/addresses.csv。选址顺序、权值顺序和有符号系数均参与指纹。跨浮点平台可能重训出不同输出，程序会在校验处退出。正式模型已静态写入 HHI，解码全程用整数。此入口不覆盖源码。
""")
def codec():
 dr=root/'work/release';dr.mkdir(exist_ok=True)
 msg="""# NJ3　N2～N6 固定表数的多任务联合预测

本工程内置冻结的整数模型。正常编解码不读取外部权值、训练样本或环境变量。请使用独立目录。原 R1、NJ1、NJ2 的交付不变。

## 编译

仅设置 `source/Lib/CommonLib/TypeDef.h` 的 `JVET_BJUT_NJ3_MODE`。保持重训练初始化和原公共配置。更换模式需重新构建。程序在 bin/release/ 下。

```bash
make -j
```

可用 `HHI_JOBS=3 make -j` 限制编译并行。主表 NJ3-modes.csv 列出 454 种实际模式，别名查 NJ3-links.csv。route 为 21 个按语法子任务固定的权值来源。0 回到 Current，1 使用 R1 组三，2 引用 NJ2 的 N1-M30，3 起查 NJ3-banks.csv。主表 n 和 weight_B 仅计 N2～N6。scope1 非零应另加 N1 的 56 张表，Q 开启另加 150 张。

| 宏 | 作用 |
|---:|---|
| 0 | 重训练 Current |
| 1、2、3、4、5 | 原 R1 的 N5、N4、N2、N3、N6 单开 |
| 6、7、8、9、10 | 新 S 的 N5、N4、N2、N3、N6 单开 |
| 15、16 | N5-M、N4-M 单开，保留低 QP 的读取上限 |
| 24、30、54 | N4 和 N5 联合，依次为原 R、首选 S、限读取 M，默认 30 |
| 25、31、43 | N2～N6 五族联合，依次为 R、S、P |
| 27、385、33 | 原 R1 组三完整、原整模仅替换 N4 和 N5、原整模替换 N2～N6 |
| 35、47 | N1 使用 M30，N2～N6 分别用 S、P，Q 保留 |

S-45 默认使用 0xAB1E。原 R1 保留已核对的原身份。实验解码器按 SPS 标识识别本工程内置的模式，不按配置或序列选模型。修改权值、地址或规则需另分配新身份。本工程仅作研究，454 个开关打包后包含的大量未选代码与权值不属于单个候选的硬件存储。

## 原生小样示例

```bash
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/BQMall.cfg -i /path/to/BQMall.yuv -fs 64 -f 32 -q 32 -o enc.yuv -b test.bin --SEIDecodedPictureHash=1 --OutputBitDepth=10
bin/release/DecoderApp -b test.bin -o dec.yuv --SEIDecodedPictureHash=1 --OutputBitDepth=10 --UpscaledOutput=2
cmp enc.yuv dec.yuv
```

RA 使用 cfg/encoder_randomaccess_nx2High.cfg。配置、起点、帧内周期和实测输入指纹见数据包 csv/cases.csv。报告中的效率为固定决策短窗整数重放。小样复编码验证重建和语法一致性。未做正式全帧。
"""
 put(dr/'NJ3.md',msg)

 base0=origin;full=[];src0=[];proof=[]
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
 full.append(('HHI/NJ3.md',dr/'NJ3.md'))
 pack(release/'source.zip',src0);pack(release/'NJ3-HHI.zip',full)
 kit=release/'trainer'
 pack(release/'NJ3-training.zip',[(str(q.relative_to(kit)),q)for q in sorted(kit.rglob('*')) if q.is_file()])
 write(tables/'packages.csv',[dict(name=f.name,bytes=f.stat().st_size,sha256=sha(f))for f in [release/k for k in ('source.zip','NJ3-HHI.zip','NJ3-training.zip')]])
def capture_check():
 dr=release/'trainer';out=root/'work/repeated'
 test=next(iter(get('bvi')));k=test['case']
 tmp=root/'work/one';tmp.mkdir(exist_ok=True)
 f=tmp/(k+'.bin')
 if not f.exists():f.symlink_to(W0[k]['file'])
 subprocess.run([sys.executable,'-B',dr/'reproduce.py','--streams',tmp,'--hhi',proj,'--out',out,'--jobs','3','--capture-check'],check=True)

 v=idx(get('bvi'),'case','family','part');result=[]
 for g in groups:
  path=out/'traces'/k/f'g{g}.dat';assert sha(path)==v[k,str(g),'0']['sha']
  result.append(dict(sample=k,source=sha(f),family=g,data=sha(path),matched=1))
 write(tables/'collector_check.csv',result)
if __name__=='__main__':
 if 'kit' in sys.argv:trainkit()
 if 'codec' in sys.argv:codec()
 if 'capture' in sys.argv:capture_check()
