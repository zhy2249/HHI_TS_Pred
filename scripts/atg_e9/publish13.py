from data13 import *
labels={'CE3':'C/E 三帧','CE32':'C/E 32 帧','B3':'B 三帧','CE3alt':'C/E 异位三帧','C32alt':'C 异位 32 帧','B8':'B 八帧'}
def publish():
    stage=(t/'spectrum13.md').read_text()
    screen='|方法|C/E 三帧|B 三帧|五条 C/E 32 帧|\n|---|---:|---:|---:|\n'
    for folder,base,cases in [
        ('generic','d13_',[('scalar','基本位置及历史'),('radial','加入最后位置几何'),('local','再加完整邻域')]),
        ('geometry','h13_',[('ellipse','归一化方向'),('occupancy','加入模板占用'),('separate','切片分开拟合'),('mixed','三视图融合'),('primary','只修正幅值'),('head','只修正帧内')]),
        ('selective','where13_',[('start','最先三位置'),('edge','强制邻近条件'),('intra_level','帧内幅值')])]:
        a=rows(part/folder/(folder+'_means.csv'))
        for code,caption in cases:
            z={x['scope']:x for x in a if x['method']==base+code and x['reference']=='s10_pair'}
            screen+='|'+caption+'|'+'|'.join(pct(z[k]['bd_611_pct'],5)for k in ('CE3','B3','CE32dev'))+'|\n'
    a=rows(part/'s13_means.csv')
    rate='|范围|方法|对 Current|对 M|直接父版本|对父版本|\n|---|---|---:|---:|---|---:|\n'
    ledger='|范围|方法|参考|Y|U|V|6:1:1|完整性|\n|---|---|---|---:|---:|---:|---:|---|\n'
    for group in ['CE32','B8','B3','CE3','CE3alt','C32alt']:
        for meth,par in control.items():
            z={x['reference']:x for x in a if x['scope']==group and x['method']==meth}
            if group in ('CE32','B8','B3','CE3'):
                rate+=f"|{labels[group]}|{preferred[meth]}|{pct(z['Current']['bd_611_pct'],4)}|{pct(z['E85-M']['bd_611_pct'],4)}|{preferred[par]}|{pct(z[par]['bd_611_pct'],4)}|\n"
            for ref in ['Current','E85-M',par]:
                y=z[ref];ledger+=f"|{labels[group]}|{preferred[meth]}|{preferred[ref]}|{values(y)}|{y['sequences']} 片四点齐，重写和原生解码|\n"
    clock='以同一机器的逻辑核 10 固定测量。独立重训练 Current、CP3、S8-12、S10-20、S13-22 和 S13-24 交替六轮，按点取 CPU 秒中位数后求和。每批先预热，每种方法在每个点占过六种不同顺序位置。核验输入、程序身份、解码结果及逐帧 MD5。额外公共提速关闭。三批分别以同轮相同工作量的 Current 为分母。\n\n|范围|方法|CPU 秒|相对 Current|最高单点|\n|---|---|---:|---:|---:|\n'
    for label,folder in [('三帧','pilot13'),('32 帧','long13'),('B 八帧','ritual13')]:
        check_clock(part/folder)
        for z in rows(part/folder/'means.csv'):
            clock+=f"|{label}|{z['method']}|{float(z['seconds']):.4f}|{float(z['pct_Current']):.2f}%|{float(z['peak']):.2f}%|\n"
    clock+='\n'+(t/'clock13.md').read_text().strip()
    stage=stage.replace('@SCREEN@',screen).replace('@RATE@',rate).replace('@CLOCK@',clock)
    deriv=(t/'derivation13.md').read_text().replace('；','。')
    write(d/'17_risk.md',deriv)
    hand='''## 六　脚本需求交接单

```text
请按 scripts/README_批量测试规范.md 仅做短窗预检。
1. 轮次与源码　test_ATG_E913_short，HHI_TS_pred，codex/atg-e9-lab 文档分支。源码为本地冻结独立包 E9-S13R1-HHI.zip 及重训练 Current、CP3、S8、S10。按 docs/experiments/atg_e9/19_build.md 核验身份。
2. 方法与顺序　按 19_build.md 第二节的 0 至 7，分别建立程序，清空互斥环境，只有一个模式变量。各自配套解码器解码。
3. 对照与通道　原始重训练 Current，匹配 retrained_cabac_anchor_20261211，LBeu1。候选 LBeu2，对照两通道的编译、输入和工具参数。直接比较 Current、E85-M 及相应父版本。
4. 测试矩阵　LB_HIGH，NumSignPred=4，步长 1，QP22/27/32/37。RaceHorsesC 起始 160 连续 3 帧，FourPeople 起始 448 连续 3 帧，RitualDance 起始 256 连续 8 帧。每方法 12 点，共 96 个预检点。保持片名及长度分组。
5. 程序与产物　EncoderApp、DecoderApp，分析器只构建。实测如另获许可需留完整命令、输入和程序指纹、净位数和文件总字节、三分量质量、每帧哈希、编解码 CPU 秒。关闭额外公共优化、统计与跟踪。
6. 写表与回传　每组齐备时写 reports/，含确认的运行计划、身份、逐点状态和质量。分量独立积分后按 6:1:1 加权，无效点不补。
7. 本轮验收　仅在本地离线构建和模拟调度，不实际提交。不启动正式全帧。请回复最小复制清单、无参数入口、输出位置及预检结果。
```'''
    write(d/'18_spectrum.md',stage+'\n\n'+hand)
    build='''# E9.13　发布版 S13R1 编译与运行

## 一　独立构建与回退

仅采用修订版 S13R1。初版 S13 对节点前语法有同步故障，已隔离，不应用于实验。修订版在研究工作树内的 `runs/atg_e9_20261217/versions/S13R1/HHI`，完整包 `E9-S13R1-HHI.zip` 和独立 `E9-S13R1-source-only.zip` 只作本地交接。清单 `E9-SHA256SUMS` 共 1,373 项，摘要 `1e045a500d5f4dc033f860cf2896d9196dd23663092859a1ff86e6468ddf39dd`。

进入解压目录 HHI，运行 `sha256sum -c --quiet E9-SHA256SUMS` 和 `make -j`。Linux x86-64，GCC 11.4，CMake 3.22，Release，AVX2，关闭 LTO。包含普通编解码器和解码分析器。先前版本的码流标记保留。未知标记应拒绝。程序、模型与修订摘要在[数据目录](../results/atg_e9_20261217/part7/README.md)。

控制头为 `source/Lib/CommonLib/Atg85Config.h`。`JVET_BJUT_ATG_E9` 的编译默认值仍为 18，因此无环境覆盖时继续选 S10-18。编译关闭 E9 后旧工具仍服从各自设置。运行前清除 HHI_ATG 各版本的环境变量，只设下面一项。仅设 `HHI_ATG_E9=0` 的目标为无实验标记的 Current 路径。计时应使用独立重训练参考程序。

## 二　方法表

|编号|方法|版本与环境|mode|SPS|
|---|---|---|---:|---|
|0|Current|原始重训练参考|原版|无|
|1|E85-M|CP3，HHI_ATG_E85=5|11|0xe855|
|2|S8-12|S8，HHI_ATG_E9=12|23|0xe91c|
|3|S10-20|S10，HHI_ATG_E9=20|31|0xe924|
|4|S10-18|S10，HHI_ATG_E9=18|29|0xe922|
|5|S13-22|S13R1，HHI_ATG_E9=22|33|0xe926|
|6|S13-23|S13R1，HHI_ATG_E9=23|34|0xe927|
|7|S13-24|S13R1，HHI_ATG_E9=24|35|0xe928|
|附加|S13-25|S13R1，HHI_ATG_E9=25|36|0xe929|

编码器启动显示 `compiled=18 revision=S13R1` 和选择的 mode，解码器从 SPS 自动读取相应 profile。旧版本单独核对 `revision=CP3`、`revision=S8` 和 `revision=S10`。S13-25 用于比较另一父版本，已在本地核验，在下面的短窗脚本预检中不计入 96 点。
'''
    write(d/'19_build.md',build+'\n\n'+hand.replace('## 六','## 三'))
    write(part/'README.md',(t/'index13.md').read_text())
    links('part7','18_spectrum.md','E9.13　末位置几何与风险集校准','LB_HIGH，步长 1，QP22/27/32/37。60 个四点窗口输入和 MarketPlace 单点，四档原生解码。S13R1 修订版。无全帧结果。\n\n'+ledger,'S13-22 在 C/E 七片 32 帧对 Current 为 −2.30138%，对 S8-12 为 −0.05270%。S13-24 对 Current 为 −2.14808%，对 S10-20 为 −0.01731%。原生两点与重放一致。初版失败及同流复查单列。')
    insert(d/'README.md','当前仅有阶段证据','[风险集推导](17_risk.md) · [S13R1 独立构建](19_build.md)','17_risk.md')
    insert(baseD/'README.md','- [E9　统一','- [E9.13　风险集推导](atg_e9/17_risk.md) · [运行和短窗预检](atg_e9/19_build.md)','atg_e9/17_risk.md')
if __name__=='__main__':publish()
