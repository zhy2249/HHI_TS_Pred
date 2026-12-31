from native import *
import tempfile
def zip0(name,paths):
 assert len({fn for fn,f in paths})==len(paths)
 with zipfile.ZipFile(name,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for n,q in paths:
   assert not Path(n).is_absolute()and '..'not in Path(n).parts and q.is_file()
   z.write(q,n)
 with zipfile.ZipFile(name)as z:assert not z.testzip()
 log('pack',name.name,len(paths),name.stat().st_size)
def prepare():
 dr=root/'work/deliver';dr.mkdir(exist_ok=True)
 info="""# NJ1 · R1 四项划分的独选与合并

在独立副本中编译。权值和模型均在工程内，运行时无需参数文件、环境变量或训练工具。原 HHI 授权见 COPYING。交付版只改动了默认选择值。保留原三组、FD2 及 SF1 的历史版本。

## 切换

在 `source/Lib/CommonLib/TypeDef.h` 仅设置 `JVET_BJUT_NJ1_MODE` 的整数值。`CABAC_RETRAINED_INIT` 保持 1，`JVET_BJUT_ATG_E10` 由本选择派生。切换后重编译。

| 模式 | 含义 |
|---|---|
| 0 | 重训练 Current，关闭本实验 |
| 1 | R 原组三完整 N1，SPS 为 0xD311 |
| 2、3 | A 时域与 W 非时域的完整 N1 |
| 4 | SF，沿用 U6 并保留另三项 |
| 5、6、7 | H、B、L 独选后直接合并 |
| 8 | H56，受限的高分候选对照 |
| 9、10、11 | L28、L27、L40，精简联合方案 |
| 12 | H78，先联合后筛选 |
| 13 | B56，均衡重分配 |
| 17 | Pr，保留原表的 56 表方案。交付默认，SPS 0xD811 |

NJ1-modes.csv 每行一个非重复模式。units 顺序是 SplitFlag、SplitQtFlag、SplitHvFlag、Split12Flag，各数字对应 NJ1-banks.csv 的 index。相同选项合并为相同模式。NJ1-aliases.csv 记录全部别名。例如 H-2 仅开高收益四叉，H-minus2 关闭该项，H-swap2 仅把四叉替换到原 N1，H-Six 与 H-Full 分别把整个 N1 放回原六项和原整模。

## 构建和核验

```bash
make -j
```

需要降低内存峰值时可使用 `HHI_JOBS=4 make -j`。Release 程序在 bin/release/。下面的输入替换为相应原片。

```bash
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/BQMall.cfg -i /path/to/BQMall.yuv -fs 64 -f 32 -q 32 -o enc.yuv -b test.bin --SEIDecodedPictureHash=1 --OutputBitDepth=10
bin/release/DecoderApp -b test.bin -o dec.yuv --SEIDecodedPictureHash=1 --OutputBitDepth=10 --UpscaledOutput=2
cmp enc.yuv dec.yuv
```

对照启动标识、SPS identity、帧数及逐帧哈希。RA_HIGH 使用 cfg/encoder_randomaccess_nx2High.cfg，帧内周期和测试位置见案例清单。所有非零解码器可读本轮全部 290 种模式及 Current 码流。新标识限本次冻结规则，修改权值、规则或开关语义需另给标识。实验语法只适合配套程序。本轮未执行正式全帧，也未开放码率控制。
"""
 put(dr/'NJ1.md',info.replace('`',chr(96)))
 header='source/Lib/CommonLib/TypeDef.h'
 put(dr/'TypeDef.h',replace((proj/header).read_text(),'#define JVET_BJUT_NJ1_MODE 8','#define JVET_BJUT_NJ1_MODE 17'))
 src=[];all0=[];checks=[]
 for f in sorted(proj.rglob('*')):
  if not f.is_file():continue
  t=f.relative_to(proj);name0=t.parts[0];n=str(t);q=(dr/'TypeDef.h')if n==header else f
  if name0 in ('bin','lib','build')or 'keystore'in t.parts:continue
  if f.suffix.lower()in ('.key','.crt','.der','.enc','.bin','.exe','.a','.o','.log','.yuv','.pyc','.pem')or any(s.startswith('.git')for s in t.parts):continue
  all0.append(('HHI/'+n,q))
  if name0=='source':
   src.append((n,q));checks.append(dict(file=n,original=sha(origin/t),measured=sha(f),delivered=sha(q),bytes=q.stat().st_size))
 assert set(n for n,q in src)=={str(x.relative_to(origin))for x in (origin/'source').rglob('*')if x.is_file()}
 write(tables/'files.csv',checks);write(tables/'changes.csv',[r for r in checks if r['original']!=r['delivered']])
 all0.extend([('HHI/NJ1.md',dr/'NJ1.md'),('HHI/NJ1-aliases.csv',tables/'aliases.csv')])
 for t in re.findall(r'scripts/[\w.]+\.cpp',(proj/'CMakeLists.txt').read_text()):assert any(n=='HHI/'+t for n,q in all0)
 z1=release/'source.zip';z2=release/'NJ1-HHI.zip'
 zip0(z1,src);zip0(z2,all0)
 write(tables/'packages.csv',[dict(name=v.name,bytes=v.stat().st_size,sha256=sha(v))for v in [z1,z2]])
def validate():
 with tempfile.TemporaryDirectory(dir=root/'work') as td:
  with zipfile.ZipFile(release/'NJ1-HHI.zip')as z:z.extractall(td)
  dr=Path(td)/'HHI'
  with zipfile.ZipFile(release/'source.zip')as z:
   assert all(hashlib.sha256(z.read(q['file'])).hexdigest()==sha(dr/q['file'])==q['delivered']for q in get('files'))
  assert rows(dr/'NJ1-modes.csv')==modes
  with (root/'log/cleanbuild').open('wb')as w:
   subprocess.run(['make','-j'],cwd=dr,stdout=w,stderr=subprocess.STDOUT,env={**os.environ,'HHI_JOBS':'5'},check=True)
  dec0=dr/'bin/release/DecoderApp';enc0=dr/'bin/release/EncoderApp'
  res=[]
  for c in ('LB','RA'):
   old0=root/'native/Pr-ALL'/c;src0=old0/'v.bin';f=root/'finished'/c
   if c=='LB':
    a=rd(old0/'enc.cmd')[3:];a[0]=str(enc0)
    a=[s.replace(str(proj),str(dr))for s in a]
    run(a,f,'enc',0);assert sha(f/'v.bin')==sha(src0)
   run([dec0,'-b',src0,'-o','dec.yuv','--SEIDecodedPictureHash=1','--UpscaledOutput=2','--OutputBitDepth=10'],f,'dec',0)
   t=(f/'dec.log').read_text();assert t.count('(OK)')=={'LB':5,'RA':41}[c]and 'mode=17 identity=0xD811'in t and sha(f/'dec.yuv')==sha(old0/'rec.yuv')
   res.append(dict(mode=17,cfg=c,frames=t.count('(OK)'),encoder=sha(enc0)if c=='LB'else'',decoder=sha(dec0),stream=sha(src0),recon=sha(f/'dec.yuv')))
  write(tables/'release_check.csv',res)
  def unit(key):
   lib,stem=key.split('/')
   scope='App'if lib=='EncoderApp'else'Lib'
   fp=dr/'build/vscode-r/source'/scope/lib/'CMakeFiles'/(lib+'.dir')/'flags.make'
   args=sum([shlex.split(l.split(' = ')[1])for l in fp.read_text().splitlines()if l.startswith('CXX_')],[])
   cpp=dr/'source'/scope/lib/(stem+'.cpp')
   s=run(['g++',*args,'-fsyntax-only','-DJVET_BJUT_NJ1_MODE=0',cpp],root/'work'/'off',stem)
   return dict(source=str(cpp.relative_to(dr)),mode=0,status=s['status'],kind='syntax')
  names0='EncoderApp/encmain EncoderLib/EncLib EncoderLib/BinEncoder EncoderLib/CABACWriter EncoderLib/VLCWriter DecoderLib/BinDecoder DecoderLib/CABACReader DecoderLib/VLCReader CommonLib/Contexts CommonLib/ContextModelling'.split()
  with cf.ThreadPoolExecutor(3)as pool:q=list(pool.map(unit,names0))
  write(tables/'off.csv',q);log('verified',len(q),'units and released source')
if __name__=='__main__':prepare();validate()
