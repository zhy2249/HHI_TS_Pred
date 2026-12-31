from deliver_docs import *
def render():
 header,toc=core()
 s=csvread('time_summary.csv')
 pick=lambda n:next(r for r in s if r['profile']==n)
 def fmt(q):return '%.2f%%'%float(q)
 prices=table(['窗口','模式','点数','CPU 秒和','对同轮 J3','最慢相对点'],[[x['frames']+' 帧',x['profile'],x['points'],'%.4f'%float(x['seconds']),fmt(x['ratio']),fmt(x['worst'])]for x in s])
 rec=f"""**优先保留 F5，再以 F3 核对保留概率标记的价值。** 在 RaceHorsesC 与 FourPeople 各三帧的四点原生闭环上，F5 对 J3-Add 节省 0.28861%，F3 节省 0.28333%。F3 直接对 F5 为 +0.00567%。F5 依赖已有系数支撑、既有变换和滤波前缓存。没有证据支持把这项增量归给 J3-Add 的附加预测表。F5 的 U 分量回退 0.10774%。当前证据限于两个开发短窗，尚未验证更长片段的反馈收益。

F1 和 F2 不写回参考图。在另两个片名的 32 帧四点中，F1 对 J3 的增量仅 −0.01269%，概率位的直接贡献约 −0.00059%。各模型均直接与对应原始熵模型和 Current 比较。首帧局部等效值、输出型和反馈型结果不能相互替代。0.50% 是长期方向，本次没有达到。

[数值分量与逐点](../results/atg_tq5/README.md) · [模型贡献](10_control.md) · [应用建议](13_decision.md)

"""
 synced(paper/'README.md',header+rec+toc)
 synced(paper/'usage.md',(V/'usage.md').read_bytes())
 p=paper/'11_hardware.md';src=p.read_text().split('## 11.3')[0].rstrip()
 synced(p,src+f"""

## 11.3　反馈版本的补充计时

下表单独测量，3 帧各点六轮，32 帧各点四轮。各自预热、同核交替取中位数。F3、F5 使用自己的原生码流，工作量变化已包含其中。三帧的初始化比例较高，不能与 32 帧绝对时间相除。

{prices}

这里是软件程序实测。F5 省去位图，F3 和 F5 都可原位写回。与 F1 不同，下一帧的解码工作量会变化，不能把反馈版的全部耗时差归因于多一位判断。
""")
 logrow('TS_Predictor_Experiment_Log.md','## 2026-12-20 · CabacModelTraining Z1 双向跨片验证',f"""## 2026-12-20 · TQ5 熵编码信息复用与变换域重建

[数学、工程和交接](atg_tq5/README.md) · [实测与复算](results/atg_tq5/README.md)。F1 在两片 32 帧输出端对 J3-Add 的独立增量 −0.01269%。在另两片三帧原生反馈中，F3 和无概率位图的 F5 对同一 J3-Add 分别为 −0.28333%、−0.28861%，F5 对同轮 J3 的解码时间为 {fmt(pick('F5')['ratio'])}。保留 F5 供独立长一些的短窗验证。一次裁剪顺序错误和一次进程中断的输出均已排除。未提交服务器或全帧测试。""")
 print(prices)
if __name__=='__main__':render()
