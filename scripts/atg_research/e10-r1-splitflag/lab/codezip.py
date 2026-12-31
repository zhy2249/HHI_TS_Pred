from assemble import *
import tempfile
def zipfiles(path,l):
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for n,f in l:
   assert not Path(n).is_absolute() and '..'not in Path(n).parts
   z.write(f,n)
 with zipfile.ZipFile(path)as z:assert not z.testzip()and len(l)==len(set(z.namelist()))
 print(path.name,len(l),path.stat().st_size,sha(path),flush=True)
def pack():
 put(plus/'SF1.md',"""# SF1　R1 SplitFlag 查表级交叉

请使用独立副本。内置 R1 原表，不需要训练文件、外部权值或额外编码配置。详见 SF1-modes.csv，id 是编码模式，short 是短名。保留原项目 COPYING。

在 source/Lib/CommonLib/TypeDef.h 仅调整 `JVET_BJUT_SF1_MODE`，保留 `CABAC_RETRAINED_INIT=1`。选择后在工程根目录运行 `make -j`，也可以用 `HHI_JOBS=4 make -j` 限制编译内存。程序位于 bin/release/。更换宏值后重建。

| 宏 | 实验 |
|---|---|
| 0 | 重训练 Current |
| 1、2、3 | A 时域、B 非时域、C 联合的原始 R1 SplitFlag |
| 4、5、6 | C 的完整 N1、六项、含 Q 的整模 |
| 15 | T7，三源交叉 |
| 17 | 默认 T9，以 4 张 A 表替换 4 张 C 表 |
| 110～114 | T9 接到完整 N1、六项、整模、X7、X3 |
| 150 | 仅实验身份，概率回到 Current |
| 151～186 | 表贡献诊断 |
| 187、203 | U1 共 28 表，U5 共 29 表 |
| 207 | U6，用 A08、A09、A15 替换 C12、C15、C21 |
| 208～210 | U6 接到完整 N1、六项、含 Q 的整模 |

非零模式解码器从 SPS 读取实验身份，可读本轮其余模式和原始 Current。原模式沿用原有 R1 标识，新组合采用单独的实验标识，不能用原三组程序读取。SF1 的模式序号和 FD2 相互独立。改变语义时应另行分配标识。请勿将实验流当作标准兼容码流。

例如使用 LB_HIGH 的 BQMall 窗口核验重建。将输入路径换成本机路径。

```bash
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/BQMall.cfg -i /path/to/BQMall.yuv -fs 64 -f 32 -q 32 -b t.bin -o enc.yuv --SEIDecodedPictureHash=1 --OutputBitDepth=10
bin/release/DecoderApp -b t.bin -o dec.yuv --SEIDecodedPictureHash=1 --OutputBitDepth=10 --UpscaledOutput=2
cmp enc.yuv dec.yuv
```

RA_HIGH 使用 cfg/encoder_randomaccess_nx2High.cfg。核对日志的 SF1、mode、identity 和逐帧哈希。测试的点表由固定决策精确整数重放产生，原生测试范围见研究报告。

本工程默认是精简计算后的 214 模式构建。若需恢复首版 149 模式的计时布局，在副本中把 SF1-original149 内文件覆盖同相对路径重建，首版已修正 B22 状态依赖。表值相同，扩展版增加条件跳过和后验模式。二者时间分开统计。
""".replace('`',chr(96)))
 for q in get('changes'):
  r=q['file']
  if q['main']!=q['extended']:
   t=plus/'SF1-original149'/r;t.parent.mkdir(exist_ok=True,parents=True)
   shutil.copyfile(proj/r,t)
 shutil.copyfile(proj/'SF1-modes.csv',plus/'SF1-original149/SF1-modes.csv')
 z=[];src0=[]
 for q in sorted(plus.rglob('*')):
  r=q.relative_to(plus);n=r.parts[0]
  if not q.is_file()or n in ['bin','lib','build']or 'keystore'in r.parts:continue
  if q.suffix in ['.key','.der','.yuv','.o','.obj','.a','.pyc','.pem','.exe','.bin']or any(s.startswith('.git') for s in r.parts):continue
  if n=='source':src0.append((str(r),q))
  z.append(('HHI/'+str(r),q))
 assert {t[0]for t in src0}=={str(x.relative_to(origin))for x in (origin/'source').rglob('*')if x.is_file()}
 for f in re.findall(r'scripts/[\w.]+\.cpp',(plus/'CMakeLists.txt').read_text()):assert any(s=='HHI/'+f for s,q in z)
 items=[release/'source.zip',release/'SF1-HHI.zip']
 zipfiles(items[0],src0);zipfiles(items[1],z)
 with tempfile.TemporaryDirectory(dir=root/'work')as tmp:
  with zipfile.ZipFile(items[1])as zipf:zipf.extractall(tmp)
  dr=Path(tmp)/'HHI'
  with zipfile.ZipFile(items[0])as zipf:
   assert all(sha(dr/q['file'])==hashlib.sha256(zipf.read(q['file'])).hexdigest()==q['sha']for q in get('builds'))
  run(['cmake','--preset','vscode-r','-G','Unix Makefiles','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],dr,'config')
 write(tables/'packages.csv',[dict(file=f.name,bytes=f.stat().st_size,sha256=sha(f))for f in items])
if __name__=='__main__':pack()
