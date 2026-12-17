# E10 · 独立原生点与等价实现核验

Current、U2 cap、U3 deep。LB_HIGH，QP22/27/32/37，步长 1，BQMall 416 与 Johnny 224 各 3 帧。native 表为重训练 Current 的直接原生对比。enc_sec 为应用报告的用户秒，enc_cpu 为可用时记录的进程用户加系统 CPU 秒，缺项留空。BQMall 原版 Current 通过码流内的帧哈希校验编码重建，encoder_recon 留空。其余还对照编码文件。U3p 的入口、四点和七片首尾交错计时分别保留，以 paired_detail.csv 的同轮结果为主，分母为同批 Current。

|查询表|行数|
|---|---:|
|[U3p_cross.csv](U3p_cross.csv)|20|
|[U3p_plans.csv](U3p_plans.csv)|76|
|[U3p_summary.csv](U3p_summary.csv)|5|
|[U3p_time.csv](U3p_time.csv)|80|
|[U3p_verified.csv](U3p_verified.csv)|112|
|[native_curves.csv](native_curves.csv)|4|
|[native_means.csv](native_means.csv)|2|
|[native_points.csv](native_points.csv)|24|
|[paired_detail.csv](paired_detail.csv)|126|
|[paired_summary.csv](paired_summary.csv)|3|
|[paired_time.csv](paired_time.csv)|168|
