from details import *
import zipfile
def package():
 file=pub/'N1-R2-kit.zip';source=pub/'N1-R2-source.zip'
 txt='''# N1-R2 复核材料

使用独立的重训练 Current 工程，基线为 e25ebd60e3df3680aa1dcb394b9f1078ea0d84da，源码树为 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93。保留原工作目录。把 N1-R2-source.zip 解压到独立副本的工程根目录，包内只有 source。附带的 Makefile 是原项目已用的低并行入口，Linux 缺少 Ninja 时使用 Unix Makefiles。按项目现有要求保留 cfg、cmake、外部依赖、模型、CMakePresets.json 等。

## 构建与控制

在上述副本的根目录使用配套 Makefile 并运行 `HHI_JOBS=2 make -j`。普通 Release，关闭 LTO。请使用独立的构建目录，不混用其他版本旧目标文件。实验只在原始编码器的最终算术编码路径生效，不改变模式搜索。TypeDef.h 中 JVET_BJUT_ATG_N1 默认 31，0 恢复 Current。S=1、P=2、R=4、V=8、J=16，编码时把选中分支位值相加，32 单独用作公共条件的对照。非零编译的普通解码器支持全部 R2 及原始 Current。身份为 0x6F00 加模式。不要把旧 R1 码流交给 R2。研究中采用的旧可执行文件与本包最终实现的唯一后续文字修改为控制宏的版本注释。

配置为随附两份 HIGH 预设，NumSignPred 为 4。两个测试序列的四点采样见 metadata/catalog.csv。普通解码示例为 `bin/release/DecoderApp -b candidate.bin --SEIDecodedPictureHash=1`。没有提供视频、原始或候选码流，也没有提供外部库和可执行文件。

## 数值复算

在本材料根目录执行 `python3 -B recheck.py`，复核 source 包及模型摘要、64 个四点平均结果及解码时间比。tables/timings.csv 是同核交替原始计时记录。tables/bvi_points.csv 为主版本，prior_points.csv 为历史训练对照。时间计费以 elapsed 之外的进程 CPU 为准。source 与 tables/programs.csv 中的身份一致。

## 训练和整数重放

lab/fitb.cpp 为 R2 的从零拟合程序，lab/fit.cpp 为 R1 对照，models 为 128 份 R2 树记录。模型文件头为两整数，之后每行第一个 cut 是原始单字节，可能本身是换行。其余两个字段是空格分开的 ASCII 整数。lab/emit.py 在独立副本内生成 N1Tables.inl，身份写入 metadata/regenerated.json。不要对二进制字段进行换行转换。

如有本机归档数据，在源包独立副本对应的目录中，以 `HHI/` 放置工程，`traces/<case>/n1.dat` 为观察器针对插入前的 Current 码流采集的记录。每条 132 字节，依次为可用位掩码、真值、小端 16 位原行和 128 个输入字节。观察器编译时额外定义 N1_CAPTURE，仅处理 Current，不用于计时。在独立副本中从 lab 子目录执行 `g++ -std=c++17 -O3 -pthread fitb.cpp -o fitb` 和 `./fitb` 可由同一份 metadata/bvi.lst 重新生成 128 个记录。应核对 metadata/freeze.json 内的 models 摘要。保留采样顺序和编译器环境，避免直接覆盖冻结结果。程序依赖原有训练数据，压缩包不含这些数据。当前已包含生成好的全部权值，不需运行训练就能编解码。

lab/replay.cpp 用于 ST2 格式的全符号事件和 N1 观察记录对齐，带整数逆解；lab/pack.py、streams.py 提供 NAL 封装核算。保留项目本地分析脚本作方法复核，涉及历史路径的工具依赖原有工作目录。调整模型后务必另外分配实验身份，避免旧码流误解码。主方法报告和结果内的跳转按 Git 目录布局编写，离线直接打开同名文件或查阅 PDF 与 Excel 即可。
'''.replace('；','，')
 files=[(source,source.name),(proj/'Makefile','Makefile'),(lab/'recheck.py','recheck.py'),(base0/'n1_method.md','n1_method.md'),(base0/'n1_results.md','n1_results.md')]
 for f in ['encoder_lowdelay_nx2High.cfg','encoder_randomaccess_nx2High.cfg','per-sequence/BQMall.cfg','per-sequence/Johnny.cfg']:files.append((proj/'cfg'/f,'cfg/'+f))
 for f in ['fitb.cpp','fit.cpp','replay.cpp','emit.py','core.py','pack.py','streams.py','writer.inc','read.inc','observer.py','clock.py','price.py','rd.py','effect.py','extra.py','capture.py','native.py','batch_test.py','batch_identity.py']:
  files.append((lab/f,'lab/'+f))
 for f in ['catalog.csv','bvi.lst','freeze.json','train.lst']:files.append((meta/f,'metadata/'+f))
 for folder,pattern in [('ledger','*.py'),('models','*.txt'),('tables','*.csv')]:
  for f in sorted((root/folder).glob(pattern)):files.append((f,folder+'/'+f.name))
 with zipfile.ZipFile(file,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  z.writestr('README.md',txt)
  for f,s in files:z.write(f,s)
 with zipfile.ZipFile(file)as z:
  assert not z.testzip()
  with tempfile.TemporaryDirectory(dir=root/'log')as tmp:
   z.extractall(tmp);subprocess.run([sys.executable,'-B','recheck.py'],cwd=tmp,check=True)
 print(file,sha(file))
if __name__=='__main__':
 import tempfile
 base0=d/'atg_e10_mixed'
 package()
