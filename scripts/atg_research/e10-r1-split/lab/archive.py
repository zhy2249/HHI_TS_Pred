from combine import *
use="""# FD2 · R1 N1～N6 固定查表实验工程

基于 HHI 重训练 Current 与 ER1-R1 的实验分支。使用前请保留原工程。三套历史 BVI-DVC 权值已集成，无需训练文件或运行时环境变量。目录内的 COPYING 适用于原工程。

## 选择与构建

在 `source/Lib/CommonLib/TypeDef.h` 只改 `JVET_BJUT_FD2_MODE` 的整数值。`JVET_BJUT_ATG_E10` 由这个值自动导出。`CABAC_RETRAINED_INIT` 保持 1。模式对照见 `FD2-modes.csv`。更换模式请重新构建，独立目录可避免二进制混淆。

```bash
make -j
```

可用 `HHI_JOBS=4 make -j` 限制编译并行度。Release 可执行文件位于 `bin/release/`。可用同一非零模式解码器读取全部 FD2 及 Current 码流。编码模式由编译时选择。实验标识为项目内部 SPS 扩展，不兼容标准解码器。禁用实验的模式 0 用于恢复 Current。

| 模式 | 范围 |
|---|---|
| 0 | 重训练 Current |
| 1、9、17 | A、B、C 原 R1 完整版，含 Q |
| 2～7、10～15、18～23 | 分别只开 N1～N6 某一族 |
| 8、16、24 | A、B、C 六项合开，不含 Q |
| 25～180 | 细项单开、减一与局部组合 |
| 181～198 | 各六项去一 |
| 199、200、201 | X1、X2、X3，三套整族交叉。默认 201，0xC8C9 |
| 202、203～208 | X5 细分交叉 0xC8CA 及其依次去掉 N1～N6 的版本 |
| 209、210 | S1 与 X6 |

### 选路字段

将 CSV 的 route 列按文本读取以保留前导零。21 个字符依次为 N1 四项、N2 三项、N3 三项、N4 三项、N5 四项、N6 三项和 Q。0 保留 Current，1 为 VRM-L，2 为 W1，3 为 J3-Add。所有来源均用对应 R1 权值。码流身份只对冻结内容生效。修改路由、权值或状态规则后请分配新的实验标识。

### 短测示例

从本目录调用。输入替换为对应视频。RA 使用 `encoder_randomaccess_nx2High.cfg`，起点、帧数、帧内周期按结果包清单。以下是验证解码互通的例子。主结果由已有 Current 码流进行固定决策整数重放，逐点原生编码不在本轮范围。

```bash
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/BQMall.cfg -i /path/to/BQMall.yuv -fs 64 -f 32 -q 32 -b test.bin -o enc.yuv --OutputBitDepth=10 --SEIDecodedPictureHash=1
bin/release/DecoderApp -b test.bin -o dec.yuv --OutputBitDepth=10 --UpscaledOutput=2 --SEIDecodedPictureHash=1
cmp enc.yuv dec.yuv
```

编码器、解码器日志中的 mode 与 identity 应同方法表一致。工程包只附构建所需文件及实验配置，排除原始视频、编译缓存、站点脚本与示例密钥。各模式的具体计时和验证范围见结果包。
"""
def pack(files,fname,base=None):
 names=set()
 with zipfile.ZipFile(fname,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for n,q in files:
   assert n not in names and n[0]!='/' and '..'not in Path(n).parts and '\\'not in n
   names.add(n);z.write(q,n)
 with zipfile.ZipFile(fname)as z:assert not z.testzip() and names==set(z.namelist())
 print(fname.name,len(names),fname.stat().st_size,sha(fname),flush=True)
def code():
 put(proj/'FD2-使用说明.md',use.replace('`',chr(96)))
 allfiles=[];source=[];index0=[]
 for q in sorted(proj.rglob('*')):
  if not q.is_file():continue
  path=q.relative_to(proj);h=path.parts[0];s=str(path)
  if h in ('bin','lib','build'):continue
  if h=='scripts' and (len(path.parts)!=2 or q.suffix not in ('.cpp','.h','.hpp')):continue
  if 'keystore'in path.parts or any(x.startswith('.git')for x in path.parts):continue
  if q.suffix.lower()in ('.der','.key','.pem','.crt','.pfx','.o','.exe','.obj','.lib','.a','.pdb','.yuv','.log','.csv.tmp','.pyc','.bin'):continue
  if h not in ['Makefile','CMakeLists.txt','CMakePresets.json','COPYING','FD2-modes.csv','FD2-使用说明.md','source','tests','models','cfg','scripts','thirdparty','cmake']:continue
  if h=='source':source.append((s,q));index0.append(dict(path=s,bytes=q.stat().st_size,sha256=sha(q)))
  allfiles.append(('HHI/'+s,q))
 assert set(q for s,q in source)=={q for q in (proj/'source').rglob('*')if q.is_file()}
 assert {str(q.relative_to(proj))for s,q in source}=={str(q.relative_to(E/'G3'))for q in (E/'G3/source').rglob('*')if q.is_file()}
 for f in re.findall(r'scripts/[\w.]+\.cpp',(proj/'CMakeLists.txt').read_text()):assert any(s=='HHI/'+f for s,q in allfiles)
 assert (proj/'cfg/per-sequence/BQMall.cfg').exists()
 write(tables/'code.csv',index0)
 pack(source,release/'source.zip');pack(allfiles,release/'FD2-HHI.zip')
def data():
 dst=release/'data'
 dst.mkdir(exist_ok=True,parents=True)
 for a in ('csv','lab','ledger','metadata'):(dst/a).mkdir(exist_ok=True)
 for s in ['FD2-R1.md','FD2-R1.xlsx','Handoff.md']:shutil.copyfile(release/s,dst/s)
 shutil.copyfile(lab/'recheck.py',dst/'recheck.py')
 for a in (root/'ledger').glob('*.py'):shutil.copyfile(a,dst/'ledger'/a.name)
 for a in lab.iterdir():
  if a.is_file()and a.suffix in ('.py','.inc','.cpp','.h','.inl')and a.stem not in ('archive','publish','recheck'):
   shutil.copyfile(a,dst/'lab'/a.name)
 for a in meta.iterdir():
  if a.suffix in ('.txt','.list','.csv'):shutil.copyfile(a,dst/'metadata'/a.name)
 for a in tables.iterdir():
  if a.suffix in ('.csv','.json'):shutil.copyfile(a,dst/'csv'/a.name)
 for f in ('plan.md',):shutil.copyfile(root/f,dst/f)
 shutil.copyfile(root/'plus/HHI/FD2-modes.csv',dst/'metadata/FD2-modes.csv')
 put(dst/'README.md','''# FD2 冻结 R1 细拆

先读 FD2-R1.md 和 FD2-R1.xlsx。Handoff.md 为本次短测的脚本交接单。csv/all_catalog.csv 提供全部 211 模式，csv/catalog.csv 收录冻结的 210 模式，csv/register.csv 提供 N 系列累计编号。x7_code.csv 是另交 211 模式源码的逐文件指纹。code.csv 对应 210 模式基版。X7 后验实验在 x7_ 各表，计时分列。

在本目录运行 `python3 -B recheck.py`，仅用 Python 标准库和 ledger 下的项目统计实现复核数据文件、原流身份、两套窗口全部分量曲线、直接参考、模式覆盖和本轮计时。无须运行编解码器。

主窗逐点见 csv/points.csv，补窗见 csv/hold_detail.csv，分片和等权结果为对应的 curves 与 direct，补窗文件以 hold_ 开头。主窗单开表和联合版 CPU 采用不同轮次，详见报告。cpu0 记载联合版 4 轮及预热，time_clean 统一保留第 2～4 轮。cpu1 对应 60 个单开版。ER1 既有程序计时见 er1_clock.csv。数字百分比 1 表示 1%。

lab 内为本轮离线处理与验证代码快照，依赖本地 ER1、N1-V6、ST2 等历史实验目录与原始输入。为避免复制大型和受限数据，未随包附视频、样本、轨迹、二进制程序和原始码流。实际可编译工程见单独提供的 FD2-HHI.zip。此包内的数据复核可独立运行。
'''.replace('`',chr(96)))
 raw=sorted(x for x in dst.rglob('*')if x.is_file()and x.name!='SHA256SUMS')
 put(dst/'SHA256SUMS',''.join(sha(q)+'  '+str(q.relative_to(dst))+'\n' for q in raw))
 subprocess.run([sys.executable,'-B','recheck.py'],cwd=dst,check=True)
 pack([(str(q.relative_to(dst)),q)for q in raw+[dst/'SHA256SUMS']],release/'FD2-results.zip')
if __name__=='__main__':
 if 'code'in sys.argv:code()
 if 'data'in sys.argv:data()
