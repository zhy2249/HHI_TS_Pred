# TQ18　B0 与 D0 原生工程及短窗复核

本包为 AI 阶段，LB 和 RA 仅提供测试入口与计划。先看 [技术说明与结果](docs/experiments/atg_tq18/README.md)。复算已记录的 24 个 AI 编码点不需要视频或编译。测试使用 Linux、Python 3.10、GCC 11.4、CMake 3.22、GNU Make。所有命令均从工程压缩包的解压目录执行。

~~~bash
python3 -B lab/portable_ai.py
~~~

## 版本和直接构建

工程在 `HHI/`。单独的源码包可以用来替换相同版本工程的 source 目录。宏集中在 `HHI/source/Lib/CommonLib/TypeDef.h`。保留 `CABAC_RETRAINED_INIT=1`，控制 `JVET_BJUT_TQ18` 的值。0 是默认回退，1 是 B0，2 是 D0。编码器与解码器需使用相同取值。两个实验在 SPS 私有扩展中分别标明 0xb181、0xb182。试验版码流不交给其他解码器。主版本构建示例如下。

~~~bash
cmake -S HHI -B build -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF
make -C build -j3
~~~

若需复现已测版本，先使用未改过宏的独立解压目录。以下脚本按版本复制并验证输入，生成各自的完整编译目录。可以在命令后依次列出需要的 Current、B0、D0 或 off。避免在有其他任务的机器上无限制并行构建。

~~~bash
JOBS=3 bash lab/rebuild.sh
bash lab/codecheck.sh
python3 lab/same.py
~~~

- Current 为 TQ17 的未改动重训练原始源码，使用 TQ18-vs-Current.patch 逆向还原并核对 Current.sha256。
- B0 先于 D0 编译。TQ18-B0-original.patch 在统一源码的副本恢复当时的源文件，包括值 1，校验 B0.sha256。统一源码改为 1 时四个受影响的翻译单元在去除构建路径、空白及检查行号后预处理一致。对比工具 same.py 使用各自的 CMake flags。
- D0 使用统一源码，把宏置为 2。off 使用默认 0。off 增加私有码流的拒绝保护及实验身份打印。原始程序和 off 禁止在结果表里互相替代。
- 源码清单排除 CMake 自动产生的 Lib/CommonLib/version.h。二进制哈希可能受绝对路径和编译器影响。编译后先用小块核对后退和不兼容身份。

## 实际复现

使用原有 8 位 4:2:0 文件。复现工具默认从 ~/videos/classC/RaceHorses_832x480_30.yuv 和 ~/videos/classE/FourPeople_1280x720_60.yuv 读取。verify_inputs.py 按 reference/points.csv 检查配置、视频窗口、帧数及起点。为复现计时安排建议 12 个逻辑核（0～11）及足够内存。移植到更少的核时需要调整 runner.py、long.py 和 bench.py 中的绑核及并发度，重新单列时间结果。

~~~bash
python3 lab/verify_inputs.py
bash lab/smoketest.sh
bash lab/short.sh
python3 lab/analysis.py strict
~~~

short.sh 只覆盖本文短窗。先做三版的 AI 四点，再做 LB、RA 四点，完成后单核交错复测解码。初次执行会占用较长时间。AI 在这份复现入口中按版本串接，首次实测则是同一工作点的前一版本完成后接续下一版本，避免等待其他工作点。两者使用相同的输入、命令和工作点绑核，负载会影响计时。附加的 AI 单帧换核诊断可在空闲时独立运行 `python3 lab/paired.py`。不支持在资料不全时补造结果。只可复用程序和计划一致、校验通过的已完成点。

主输出在 run/版本/配置_序列_qQP/。每点保留 plan.json、enc.log、dec.log、stream.bin、frames.csv、计时与核验记录。确认编码输出、独立解码重建及逐帧摘要后清理两个临时 YUV。tables/ 为新结果，reference/ 为初次数据的派生表，二者分开。不能把 portable.py 复算等同于重跑编解码。只提供所测五个配置文件，无视频、原码流、运行程序、密钥库或全帧提交入口。
