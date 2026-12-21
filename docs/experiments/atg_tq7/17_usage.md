# 17　构建、身份与数据核验

## 17.1 两份独立工程

两套实现均以原始重训练 Current 源码树 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93 为起点，互不叠加。主工作树及已有交付保持不变。Git 分支 codex/atg-tq7 只同步文档和轻量结果。实验实现通过配套源码包、工程包及补丁交付。

| 包名 | TypeDef.h 中 JVET_BJUT_TQ7 | 启动身份 |
|---|---:|---|
| TQ7-C2-HHI.zip | 2 | TQ7-C2=0xD7A2 |
| TQ7-N1-HHI.zip | 1 | TQ7-N1=0xD7A1 |
| 各自独立副本 | 0 | TQ7=0 |

两份包使用同名开关，值 1 与 2 限于各自版本，均保留 CABAC_RETRAINED_INIT 为 1。没有运行时选模参数。源码替换包只含 source 目录，C2 保持 371 个源文件，N1 另含 TQ7Inverse.inl 及 TQ7Weights.inl。两种补丁均基于干净 Current，TQ7.patch 对应 N1，TQ7-C2.patch 对应 C2。

## 17.2 使用步骤

解压工程，进入其中的 HHI 目录。Linux 使用 GCC 11.4、CMake 3.22.1、Release。执行以下命令。在没有 Ninja 时，工程入口选择 GNU Make，默认关闭 LTO 并限制同时编译的任务数。所有默认目标包含普通编解码器、DecoderAnalyserApp 及 CabacTraining。

~~~bash
make -j
~~~

在另一个空目录解压相同包，改为宏 0 重新构建可恢复 Current。已验证 N1 与 C2 的关闭版本在指定裁剪点复现原始 Current 码流和重建。启用版对不同私有标识及无标识的输入进行负例检查。关闭版拒绝槽 7。原始解码器并不保证识别实验语义。

## 17.3 复算入口

解压 TQ7-materials.zip 后从其中 TQ7 目录执行 python3 verify_tables.py，即可用项目脚本核对逐点、分量、逐 QP 替换及加权结果。用 reproduce.py、已编译工程和对应原始序列可重做一个实际编码点，命令示例见材料说明。独立诊断程序不进入发布编解码器。
