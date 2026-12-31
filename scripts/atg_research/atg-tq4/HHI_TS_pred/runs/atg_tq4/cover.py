from ref import *
p=(P3/'render.py').read_text().replace('TQ3','TQ4').replace('2026.12.19','2026.12.20').replace('率失真几何与可恢复的量化表示','变换量化结构与率失真优化').replace('R2 重建与实际代价','重建集合和编码选择').replace('解码器能恢复什么，编码器又应为此付出多少代价','从首个非零级的暴露条件到可传输的重建规则')
p=p[:p.index('同一量化字可以')] +r'''在四段开发窗口中，对原格点重新选字可获得约 0.128% 的局部等效节省。联合设计的 U1 另有约 0.049%。新格点本身有负点，尚无证据表明能稳定降低等质量码率。
]
#v(18pt)
#text(size:11.4pt,weight:"bold")[同一入口下，格点本身贡献多少]
#v(10pt)
#let graph(n,b,d) = grid(columns:(63pt,245pt,1fr),align:left+horizon,gutter:6pt,text(size:10pt)[#n],stack(dir:ttb,spacing:4pt,
 grid(columns:(42pt,1fr),gutter:1pt,align:left+horizon,align(right,[]),rect(width:(b*1000pt),height:8pt,fill:blue,stroke:none)),
 grid(columns:(42pt,1fr),gutter:1pt,align:left+horizon,align(right,if d<0 {rect(width:(-d*1000pt),height:8pt,fill:rgb("#b35439"),stroke:none)}else{[]}),if d>0{rect(width:(d*1000pt),height:8pt,fill:teal,stroke:none)}else{[]})
),stack(dir:ttb,spacing:2pt,text(size:9pt,fill:blue)[#b%],text(size:9pt,fill:if d<0 {rgb("#b35439")}else{teal})[#d%]))
#grid(columns:1,gutter:11pt,graph("Race · 27",0.0935,0.0150),graph("Race · 37",0.1061,-0.0305),graph("Four · 27",0.1657,0.0835),graph("Four · 37",0.1468,0.1273))
#v(11pt)
#text(size:9pt,fill:blue)[蓝色为原格点重选] #h(12pt)#text(size:9pt,fill:teal)[绿色为新格点净改善] #h(12pt)#text(size:9pt,fill:rgb("#b35439"))[棕色为回退]
#v(8pt)
#text(size:9pt)[各点以三帧总 bit 为分母。新格点列已计规则及标识，正值为节省。]
#v(18pt)
#grid(columns:(74pt,1fr),gutter:9pt,
text(fill:teal)[第 1–4 节],[样本覆盖、格点曝光、P1 与真实价格],
text(fill:teal)[第 5–9 节],[稳健投影、U1、可解码规则和最优选择],
text(fill:teal)[第 10–12 节],[受控消融与真实闭环],
text(fill:teal)[第 13–14 节],[实现成本、结论与建议])
#v(1fr)
''' +p[p.index('#text(size:9pt,fill:teal)[只报告'):]
p=p.replace('r.stdout=r.stdout.replace("parallel z parallel"','''r.stdout=re.sub(r'parallel ([^$]*?) parallel',lambda m:"norm("+m[1]+")",r.stdout)
    r.stdout=r.stdout.replace("parallel z parallel"''')
(R/'render.py').write_text(p)
