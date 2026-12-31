from record3 import *
names={'s3_synth':'S3-8','s3_rich':'S3-9','s2_med':'S2 中档','s2_high':'S2 高档','E85-M':'E85-M','Current':'Current'}
def publish():
    a=rows(part/'s3_means.csv')
    for v in a:assert v['method']in names
    groups={'CE3':'C/E 三帧','B3':'B 三帧','CE32':'C/E 32 帧'}
    rate='|窗口|方法|参考|Y|U|V|6:1:1|\n|---|---|---|---:|---:|---:|---:|\n'
    ledger='|范围|方法|参考|Y|U|V|6:1:1|状态|\n|---|---|---|---:|---:|---:|---:|---|\n'
    for v in a:
        if not v['method'].startswith('s3_'):continue
        line='|'+groups[v['scope']]+'|'+names[v['method']]+'|'+names[v['reference']]+'|'+values(v)+'|'
        ledger+=line+v['sequences']+' 片四点齐，固定路径写出及原生解码|\n'
        if v['reference']=='Current' or v['scope']=='CE32' and v['reference']in ('E85-M','s2_med'):
            rate+=line+'\n'
    rate+='\n其中 C 四条 32 帧组的两档分别为 −1.69919% 和 −1.76392%，E 三条分别为 −2.43120% 和 −2.51317%。S3-8 对 S2 中档在七片中六片节省，一片回退。S3-9 对 S2 高档在该组仍有损失。MarketPlace 160 三帧 QP37 的 S3-8 和 S3-9 分别为 138,232 和 138,216 位，对 Current 少 0.75814% 和 0.76963%，仅为单点码率。'
    clock='与 S2 采用同一套两组四个工作点。各自解自身的短流。每组五个方法在逻辑核 10 先预热，轮换位置五轮。各点取 CPU 秒中位数后求和，除以本轮同条件 Current。每次都复核 MD5，所有额外公共提速关闭。先前的 S2 计时单独保留。\n\n|窗口|方法|CPU 秒|相对 Current|最高单点|\n|---|---|---:|---:|---:|\n'
    for label,k in [('三帧','pilot3'),('32 帧','long3')]:
        check_clock(part/k)
        for v in rows(part/k/'means.csv'):
            clock+=f"|{label}|{v['method']}|{float(v['seconds']):.3f}|{float(v['pct_Current']):.2f}%|{float(v['peak']):.2f}%|\n"
    clock+='\nS3-8 在本轮两批均低于 105%，距离 103% 仍有约 1.55 个百分点。RaceHorsesC QP22 两批分别为 107.61% 和 108.66%。S3-9 在 32 帧组为 105.09%，未达到首选速度。S2 高档在先前七片压缩率仍优于本轮两档，现阶段优先保留 S3-8 作为兼顾计算的比较对象。尚无十二片 B/C/E 正式全帧结果。'
    body=(t/'model3.md').read_text().replace('@RATE@',rate).replace('@CLOCK@',clock)
    assert '−2.01291%' in body and '105.09%' in body
    text=(t/'build-notes3.md').read_text()
    hand=text[text.index('## 三　脚本需求交接单'):]
    write(d/'05_build.md',text)
    write(d/'06_relative.md',body+'\n\n'+hand.replace('上表 0 至 4','05_build.md 第二节的 0 至 4').replace('两节表格及清单','第二节表格及第一节清单'))
    write(part/'README.md','''# E9.3　参考条件重构与预测预算

[设计与结论](../../../atg_e9/06_relative.md) · [构建与交接](../../../atg_e9/05_build.md) · [程序身份](catalog.json) · [冻结规则](method.json)

2026-12-17。各组统一 LB_HIGH，步长 1，QP22、27、32、37。主表 CE3、B3 各两片三帧，CE32 七片各 32 帧。264 个方法点含同一窗口多方法，165 条直接曲线，660 条单点替换。相同片名不同位置及长度分开。MarketPlace 的 10 位三帧 QP37 独立列示。未含待齐的 RitualDance 四个点。未进行正式全帧实验。

- [逐序列逐 QP](s3_points.csv) 记录 HHI 位数、文件总位数、总码率、Y/U/V PSNR、Current 同点、E85-M 位数、片段位置、证据类型、码流哈希和来源。率从净位数、帧率和帧数换算。哈希 SEI 排除在 HHI 净位数外。reference 为原始 Current，offline 仅指本表未由这项核验收据覆盖，rewritten_decoded 为整数重写后原生解码，native_exact 为独立编码逐字节核对。
- [逐序列曲线](s3_curves.csv) · [分组均值](s3_means.csv) · [类别](s3_class.csv) · [单点替换](s3_qp.csv) · [替换均值](s3_qp_means.csv) · [按时间分解的位数](s3_pieces.csv) · [单点](market.csv)。逐分量按项目 PCHIP 对数码率积分，再 6:1:1 加权，最后片名等权。替换仅将所指 QP 换成候选，其余点保持相应参考，不能直接加总。分段区间从零计，两端包含，单独按前缀差计算。
- [开发对照](screen/means.csv) · [开发逐点](screen/points.csv) · [曲线](screen/curves.csv) · [替换](screen/qp.csv)。nod 取消深度，rel 加入尺度，plain 为无深度的重分配，synth 加入尺度并重分配，rich 打开更多帧间表，upper 保留高档预算，cut_D 是保留深度的重分配。开发用临时 SPS 标记，只计整数写出。主表仅对冻结模式用正式研究标记重新写出。history 与 dev32 是五片开发组的两个部分，分别有二片和三片。
- [表资源](table3.csv) · [控制检查](gates3.csv) · [从原视频编码](native.csv) · [重建逐点](reconstruction.csv) · [S2 解压构建](build_S2.csv)。重建表的 sec 为核验过程的输出，专门的性能数据另列。
- [三帧交替计时](pilot3/all.csv) · [逐点](pilot3/points.csv) · [汇总](pilot3/means.csv) · [32 帧交替计时](long3/all.csv) · [逐点](long3/points.csv) · [汇总](long3/means.csv)。两组都用同核五轮，每点五个执行位置各一次。
''')
    title='E9.3　块尺度条件与跨语法计算分配'
    ledger='LB_HIGH，步长 1，QP22、27、32、37。'+('C/E 三帧和 B 三帧各两片，C/E 32 帧七片。另有 MarketPlace 三帧单点和原生三帧双档核对。RitualDance 四点未纳入。无正式全帧结果。\n\n')+ledger
    links('part2','06_relative.md',title,ledger,'S3-8、S3-9 的七条 C/E 32 帧结果分别为 −2.01291%、−2.08503%，两条 B 三帧为 −1.00267%、−1.01986%。两批计时 S3-8 为 104.57% 与 104.55%，S3-9 为 104.82% 与 105.09%。原生验证和固定路径重写分列。')
    insert(d/'README.md','当前仅有阶段证据','[独立构建、模式与预检交接](05_build.md)','05_build.md')
    insert(baseD/'README.md','- [E9　统一','- [E9.3　研究包、构建与预检交接](atg_e9/05_build.md)','atg_e9/05_build.md')
if __name__=='__main__':publish()
