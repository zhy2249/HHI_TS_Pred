# E10.1 · 原生四点、计时、控制与交付

native 为原始重训练 Current 和四个独立程序。RaceHorsesC 272、FourPeople 336 起各三帧，四点无补值。status 为 native_checkpoint 的行保留应用日志秒作为追溯，外部 CPU 和峰值为空，不能与正常编码秒数混算。计时看 timing.csv，按工作点及轮次分组汇总见 timing_summary.csv。ratio 的分母是同批 Current 累计秒，unweighted 只作敏感性检查。serial 与 segments 使用两帧合成素材验证吞吐趋势与同步，不参加码率汇总。physical 是指定三帧的原始码流字节对照。off 和 fromzip 核对开关、分析器和重新构建。

|文件|行数|
|---|---:|
|[native_curves.csv](native_curves.csv)|8|
|[native_means.csv](native_means.csv)|4|
|[native_points.csv](native_points.csv)|40|
|[physical.csv](physical.csv)|3|
|[segments_test.csv](segments_test.csv)|12|
|[serial_check.csv](serial_check.csv)|22|
|[serial_summary.csv](serial_summary.csv)|11|
|[timing.csv](timing.csv)|1288|
|[timing_summary.csv](timing_summary.csv)|966|
