# E9.14　联合校准和中心标签的价格

[数学推导](../../../atg_e9/20_price.md) · [算法和实测](../../../atg_e9/21_joint.md) · [编译与预检](../../../atg_e9/22_build.md) · [版本目录](catalog.json) · [冻结摘要](freeze14.json)

2026-12-17。LB_HIGH，NumSignPred=4，步长 1，QP22、27、32、37。所有位置保留预定顺序。开发组有 main、classB、history、dev32。后续复核组有 hold、extra、unseen32、market、freshB。保留组的片名及部分早期版本数据在 S14 前已经见过。复用已知短窗，不作为完全未见过的内容。没有正式全帧结果。

|标识|内容|
|---|---|
|CE3|RaceHorsesC 224、FourPeople 512，各三帧|
|B3|BasketballDrive 192、Cactus 96，各三帧|
|CE32|七片 C/E 各 32 帧，其中两片在 S14 冻结后纳入|
|CE32dev|CE32 中的五个开发位置，限消融表|
|B8|RitualDance 256，连续八帧|
|CE3alt|RaceHorsesC 160、FourPeople 448，各三帧|
|C32alt|RaceHorsesC 128，32 帧|
|market|MarketPlace 160，三帧 QP37，只有单点|

### 原生核验与直接计算

- [660 个方法点](s14_points.csv) · [825 条曲线](s14_curves.csv) · [分组平均](s14_means.csv) · [类别](s14_class.csv) · [3,300 次单点替换](s14_qp.csv) · [MarketPlace](s14_market.csv)。11 种方法两两比较，每个位置给出固定方向的 55 个直接比较。先对分量分别积分再 6:1:1 加权。单点替换保留其它三个参考点，不可加和。bits 排除哈希 SEI，file_bits 为文件总位数。原始重训练 Current 的固定曲线按相同位置的实际位数和三分量 PSNR 建立。
- [305 个解码凭据](checks.csv) · [两次独立编码](native.csv) · [298 个模式和兼容性检查](gates.csv)。状态 native_current 为原始编码，integer 为整数重写，replayed_decoded 为重写后原生解码，native_exact 为已与原生编码逐字节比对。旧模式状态沿用前期资料并重新核对流摘要。native 中编码程序并发运行，秒数仅供定位。gates.csv 包含刻意使用未知标记或无效配置的预期拒绝。--help 退出码不代表视频编码失败。
- [首帧与后续分解](s14_pieces.csv) · [节点和两族事件](visits.csv) · [表大小](table14.csv)。分解按相同底层码流的首帧前缀计入必要首部，报告两个直接参考。visits 中 tier8 为 S10-20 低档小节点数，hold 与 save 为两种复用条件各自满足的节点数。首帧与后续分列，不能将节点计数当成实际硬件访存。
- [三帧](pilot14/means.csv) · [主组 32 帧](long14/means.csv) · [B 八帧](ritual14/means.csv) · [补组 32 帧](plus14/means.csv)。每组目录的 all.csv 包含 144 次实际 CPU 秒、顺序及程序和码流摘要。points.csv 保存中位数与极值。不同批次分别计算同批基线，主组和补组的百分数不可直接相减。

### 数学核查

[逐行事件](check14.csv) · [静态映射与因果代价](oracle14.csv) · [穷举和整数复核](law14.json)。窗口和族分别计价，12 为显著性，13 为幅值。identity 是截断分数原样执行，online 是因果校准器，affine 是全部合法参数对的最小值，monotone 为最优单调表，unconstrained 为逐格自由，K1 至 K8 限制响应级数。单位为名义比特。首次离线检查中，零值价格读取了尚未全部初始化的镜像项，已改为直接计算并为每个事件检查正性与对称性。只有更正后的文件进入本目录。该计算独立于编码器和重写程序。

### 开发干预

四个子目录各有 points、curves、means、qp。试验方法使用临时标记，未作为可直接运行的正式模式。每种选择同时对 Current、E85-M 和 S10-20 计算。所有正式候选使用匹配的实际标记重新核验。

- [static](static/static_means.csv) 用固定表取代原来两族的状态。six、four、two 为六、四、二表。pure 只用四级历史，raw 从零位移学习，level、intra、inter、intraLev 分别限定幅值、帧内、帧间和帧内幅值。skip 跳过帧间显著性。first 对帧间幅值用两表、帧内用四表。bypass 让两族回到原行，long 只让帧间幅值回到原行。
- [online](online/online_means.csv) 的 plain 是固定六表，joint 是两族六表加二维在线校准，small 用两表。amp、intra 分别只替换幅值或帧内。raw 从零初始位移学习。level 去掉帧间显著性替换，lite 同时减少表数。delta、short、sparse、shorter 比较四级历史和短跨度条件。anchor 只用历史和校准且保留帧间显著性。deltaOnly、shortOnly 仅对帧间显著性启用四级历史，后者要求末位置序号不超过 16。
- [reuse](reuse/reuse_means.csv) 的 intra2、intra6 给帧内两族叠加残差表，level2、level6 只改帧内幅值。cross、merge 增加帧间联合校准，后者同时改帧内显著性。reuse、carry、prune 在 merge 上分别复用低档小节点、复用全部小节点或跳过低档小节点。basis 只复用低档小节点。basic、lean、low、first、both 为不同计算负担下的配对对照。
- [center](center/center_means.csv) 对应实际生成器。merge、both、plain、delta、peak 分别映射到 S14-26 至 30。center 仅缩减低档观测，full 在 merge 中使用中心标签，short 只取中心表前两张。fineD、fine 把中心观测扩展到所有小节点。anchor 仅更改帧间系数，skip 跳过低档小节点观测。pair、region、regionD 进一步限制大节点观测。
