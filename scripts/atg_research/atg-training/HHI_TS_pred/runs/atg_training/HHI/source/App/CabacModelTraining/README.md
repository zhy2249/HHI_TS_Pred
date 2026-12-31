# CabacModelTraining

本工具对 E10-M1 的三个固定结构做整数权值微调。原有 CabacTraining 保留。模型结构在 `source/Lib/CommonLib/E10Models.inl`，三个组的权值同存于 `E10ModelWeights.inl`。采集器直接解码重训练的 Current 码流，并按所选组观察。在普通编码器、解码器和分析器里都不启用采集。

## 1. 选组与构建

在独立工程副本中修改 `source/Lib/CommonLib/TypeDef.h` 的 `JVET_BJUT_ATG_E10`。保持 `CABAC_RETRAINED_INIT=1`。组 1 为 VRM-L-M1，组 2 为 W1，组 3 为 J3-Add-M1，默认 3。宏 0 是 Current 回退，可生成训练用的原始码流。不要用已启用 E10 的码流做采集。

下文从 HHI 根目录运行，使用 Linux、CMake、C++17。每个采集组使用单独的工程副本，避免不同组写入同一个 bin 目录。

```bash
make -j
cmake --build build/vscode-r --target CabacModelCollect -j 4
bin/release/CabacModelTraining inspect
```

第一条命令完成全工程和训练器构建。第二条命令仅在需要采集时执行，需要宏 1、2 或 3。若只做离线微调，可直接配置并构建训练器，无需编译编解码器。

```bash
cmake -S . -B build/train -DCMAKE_BUILD_TYPE=Release
cmake --build build/train --target CabacModelTraining -j 4
```

## 2. 采集与清单

以下命令假设四个独立输入码流位于 `inputs/`。实际使用时请替换为自己的短序列。采集器一次处理一个文件，输出不覆盖已有文件。若码流携带解码图像哈希，务必核对每帧的 OK 及帧数。采集器无法仅凭语法辨别所有 Current 源码版本，请先核对锚点来源。

```bash
mkdir -p sample3
cp source/App/CabacModelTraining/example.tsv sample3/manifest.tsv
bin/release/CabacModelCollect -b inputs/lb.bin    -o sample3/lb.cmt
bin/release/CabacModelCollect -b inputs/ra.bin    -o sample3/ra.cmt
bin/release/CabacModelCollect -b inputs/valid.bin -o sample3/valid.cmt
bin/release/CabacModelCollect -b inputs/test.bin  -o sample3/test.cmt
```

清单列之间使用制表符。每行依次写 train、valid 或 test，任意便于追踪的标签，正的样本权重，轨迹路径。相对路径从清单所在目录解析。不同配置的样本可任意混合，标签不参与预测和模型选择。权重逐事件乘入目标，长片段通常有更大影响。文件内容完全相同的输入不允许重复。训练、验证与测试的素材帧区间仍须人工划分，两个不同码流可能来自同一原始画面。

## 3. 微调和导出

以下以组 3 为例。组 1、2 使用对应采集器得到的清单，修改 --group 即可。训练器支持所有组，与工程的当前选组宏无关。

```bash
bin/release/CabacModelTraining export --out sample3/seed.inl
cmp sample3/seed.inl source/Lib/CommonLib/E10ModelWeights.inl
bin/release/CabacModelTraining fit --group 3 --manifest sample3/manifest.tsv \
  --passes 2 --max-updates 256 --min-count 16 --ridge 0.02 \
  --out sample3/candidate.inl
bin/release/CabacModelTraining evaluate --group 3 --manifest sample3/manifest.tsv \
  --initial sample3/candidate.inl
```

- export 和 fit 从编译进训练器的权值开始。用 --initial 载入已导出的完整权值文件，便可在一份候选上继续调同组或另一组。输入必须是此版本生成的规范格式。输出总是包含三组，未选组保留输入值。--passes 0 用于原样回写。
- --passes 默认 2，允许 0～100。--min-count 默认 16。--max-updates 限制每轮可改动的单元数，省略时不限。--ridge 是每个整数表项偏离初值的二次惩罚系数。
- fit 仅在 train 上提出和验收更新。默认在 valid 回退时提示警告，仍导出供分析。显式增加 --require-valid 会要求清单有 valid 且其加权 CABAC 载荷字节数不增加，否则以非零状态退出并拒绝导出。test 的样本头参与清单排重，内容仅在 evaluate 中评分。模型选定后再查看 test。请勿按 test 反复选型。
- 同一结构的原始运行轨迹可反复使用。采集时的权值必须与训练器内置权值或传入的初值一致，才能校验原始逐 bin 预测行。换过特征结构或采集版本请重新采集。保留生成轨迹时的原始训练器及权值文件便于复算。
- 载荷计价包括实际整数区间、旁路位数、终止和字节对齐。没有计算 NAL 封装、防竞争字节、SPS 以及其它头部的实际费用。输出不是完整码率或 BD-rate。

## 4. 安装、识别与回退

先保留原包。在另一份集成工程中，明确选择与候选匹配的组，然后只替换权值文件。模型无运行时依赖。编解码双方都需要重新构建。

```bash
cp sample3/candidate.inl source/Lib/CommonLib/E10ModelWeights.inl
make -j
bin/release/CabacModelTraining inspect
```

原值的 SPS 身份分别为 0xA301、0x5D01、0xB501，原码流兼容。实际权值变化时，标识分别切换为 0xC711、0xC712、0xC713，SPS 额外写入 64 位权值指纹。指纹覆盖该组的压紧权值，供实验版本识别，不是安全认证。不同组、原值和新值混用，或同组两个新权值指纹不匹配，均须拒绝。未改变权值的组维持原标识。后续若修改字段或算法结构，须另行升级协议版本。

恢复冻结模型时，将 seed.inl 复制回 E10ModelWeights.inl 并重编。恢复 Current 时把选组宏改为 0 并重编。拟合命令从不自动安装权值。原始 E10-M1 独立包没有此工具，不能仅把新权值文件放入旧包。

## 5. 快速自检

Python 3 脚本只用于测试。C++ 训练、采集、模型导出和正常编解码不依赖 Python。

```bash
python3 source/App/CabacModelTraining/check.py --bin bin/release --group 3 \
  --lb inputs/lb.bin --ra inputs/ra.bin
```

自检使用隔离临时目录，验证采集、零轮回写、一次有限更新、回读、拒绝重复和错组输入及截断检测。完整业务核验还应使用原始像素编码，分别核对编码重建、解码图像及 Current 重建，并在目标配置上重新测试率失真表现。
