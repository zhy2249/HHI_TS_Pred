from foundation import *
s=(t/'print14.py').read_text()
old=s[s.index('for k,v in [('):s.index('    val,=',s.index('for k,v in [('))]
s=s.replace(old,"for k,v in [('E85-M','E85-M'),('S14-26','s14_merge'),('S16-31','s16_main'),('S16-35','s16_expandB'),('S16-34','s16_expand')]:\n")
for x,y in [('联合校准与小块参考观测','共享预测误差与分批更新'),('09.14','09.16'),('E9.14','E9.16'),('E9-S14','E9-S16'),('S14　短窗','S16　短窗'),('part8','part10'),('s14_means','s16_means'),('long14','long16'),('低开销预测状态的取舍与单调价格界','受限状态下的跨上下文预测与解码成本'),('−2.1805%','−2.2614%'),('−1.5838%','−1.6514%'),('S14-26 对','S16-35 对'),
    ('{cost*15:.4f}','{cost*8:.4f}'),('6.67%','12.5%'),('四个工作点','四点首批'),('S14-26 与 S14-28 在该计时组分别为 105.52% 和 104.55%。单点仍有超过 105% 的情形。报告没有正式全帧结论。','同批重训练 Current 为 100%，新增开销允许 8%。S16-35 在首批接近上限，独立复测和最高工作点见第七节。没有正式全帧结论。'),
    ('单调价格与使用等级','时间尺度与误差界'),('s14-{j+1}','s16-{j+1}')]:
    assert x in s,x
    s=s.replace(x,y)
i=s.index('for name,cuts in ');j=s.index("    s=s.replace('```text",i)
s=s[:i]+'''for name,cuts in [('24_drift.md',['二　识别','三　同一','四　七项','五　分批','六　舍入']),('25_score.md',['二　筛选','三　参考','四　短窗','五　高档','六　解码','七　波动','八　状态']),('26_build.md',['三　脚本需求'])]:
    s=(md/name).read_text()
    if name=='25_score.md':s=s.split('## 九　脚本需求')[0]
''' +s[j:]
s=s.replace("    arr.append(z)","""    if name=='25_score.md':
        z=z.replace('S16-35 的四个中间列', '#pagebreak(weak:true)\\n=== 按片名与 QP 复核\\n\\nS16-35 的四个中间列')
    arr.append(z)""")
(t/'print16.py').write_text(s)
