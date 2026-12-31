base=r'''
#let note(head,x)=block(width:100%,inset:10pt,fill:rgb("#edf5f4"),radius:4pt)[
#text(size:11.4pt,weight:"bold",fill:teal)[#head]
#v(3pt)
#set par(justify:false,leading:0.68em)
#text(size:10.6pt)[#x]]
#let lane(a,p,l,c)=grid(columns:(42mm,1fr,25mm),align:horizon,gutter:7pt,text(size:10.5pt)[#a],block(width:100%,height:8pt,fill:rgb("#eaf0f4"))[#place(left,rect(height:8pt,width:p*100%,fill:c,stroke:none))],align(right,text(size:10.2pt,fill:c,weight:"bold")[#l]))
#let badge(a,x)=block(radius:4pt,width:100%,inset:9pt,fill:rgb("#e8f2f2"))[#align(center)[#text(size:11pt,weight:"bold",fill:teal)[#a] #linebreak() #text(size:10.8pt)[#x]]]
'''
extras={}
base+="""
#set par(spacing:1.10em)
#show heading.where(level:1): set block(below:1.00em)
#show heading.where(level:2): set block(above:1.10em,below:0.8em)
#show math.equation.where(block:true): set text(size:13pt)
"""
def call(a,b):return '\n#v(14pt)\n#note("'+a+'","'+b+'")\n'
def panel(a,b,c):
 return '\n#v(16pt)\n#grid(columns:(1fr,1fr,1fr),gutter:8pt,'+','.join('#badge("'+u+'","'+v+'")' for u,v in [a,b,c]).replace('#badge','badge')+')\n'
def bars(a,pairs,scale):
 return '\n#v(16pt)\n#text(size:11.4pt,weight:"bold",fill:teal)['+a+']\n#v(9pt)\n'+'\n#v(7pt)\n'.join(f'#lane("{n}",{x/scale:.6f},"{x:g}%",{c})'for n,x,c in pairs)+'\n'
extras={
1:call("阅读顺序","第 3 至 7 节从旧字的真实价格导出选择条件。第 8 至 11 节给出付费双中心。第 12 至 15 节讨论符号共享与上界。最后给出实例、复杂度和证据边界。"),
3:panel(("后继","哪些区别可以忘掉"),("价差","哪些改变付得起"),("重建","两种方向是否互补")),
4:call("用于筛选","对每个合法类先累加两个方向各自获胜的幅度。较小的一侧连选择费都盖不住时，无需继续搜索这对候选。"),
6:panel(("1,127 对","价差不超过 ¼ 位"),("502 对","改善理想局部价格"),("0.002396%","计入原有重选后")),
8:panel(("单中心","消除共同偏置"),("剩余投影","寻找分裂方向"),("覆盖选择费","决定是否开启")),
12:panel(("同一套 EP 符号","保留老任务"),("三边乘积","中间符号相消"),("零位读出","仅改合成")),
13:call("有效的基准","两组最优值都包含相同的旧符号重选权。否则会把原表示本来就有的改进空间计入新表示。"),
15:bars("R8 行方向的三次放宽 · 局部等效节省",[("整数固定原字",.000796,"teal"),("免费选非负幅度",.15155,"blue"),("连方向也免费",.27993,'rgb("#b05d38")')],.3),
16:call("如何定位","实例序号从零起。矩形样本按几何尺寸重新分组，付费样本按原档批次排列，两者的行号不能直接关联。"),
19:panel(("55","Lean 命题"),("422,173","合成数值核验"),("41","可复算结果表")),
20:call("本轮建议","保留 Current。用计价后的双向优势判据筛选下一批主动构造的表示，再考虑原生验证。")
}
base+=r"""
#let scoreline(label, value)=grid(columns:(35mm,1fr,20mm),gutter:6pt,align:horizon,
text(size:10.6pt)[#label],block(height:14pt,width:100%,fill:rgb("#f2f5f6"))[
#place(left,dx:50%,line(length:14pt,angle:90deg,stroke:.5pt+navy))
#place(left,dx:(50+calc.min(0,value*1800))*1%,rect(height:8pt,width:calc.abs(value*1800)*1%,fill:if value < 0 {rgb("#bd633b")} else {teal}))],
align(right,text(size:10.2pt)[#value%]))
"""
extras[5]=panel(("0.00702%","近价旧池"),("0.00374%","再限同组"),("0.00329%","再限末位"))
extras[7]=call("W 和 J 不能合计","四点中有大量重复的原块。W 衡量滤波前可变几何，J 衡量七种固定读出。二者用途不同。")
extras[9]=bars("二维最优分裂的毛收益 · 相对一位费用的比例，帧间大密集块",[("学习",101.2,"blue"),("筛选",79.4,"teal"),("留出",82.5,"teal"),("留出最终误差",69.6,'rgb("#b05d38")')],115)
extras[10]=call("何处需要改变码流解释","G8 的新位必须由版本或工具约定明确。正文仅计算启用该规则后的逐 TU 费用。若正式引入新的工具开关，仍要加上开关和封装的实际开销。")
extras[11]=r"""
#v(18pt)
#text(size:11pt,fill:teal,weight:"bold")[G8 净变化 · 右侧为节省，左侧为损失]
#v(7pt)
#scoreline("滤波前误差",-0.00982)
#v(6pt)
#scoreline("局部误差",0.00551)
#v(6pt)
#scoreline("最终误差",-0.00829)
#v(6pt)
#scoreline("最终误差重选",-0.00405)
"""
extras[14]=call("如何解读上界","最后一行已经给予原预测符号任意有利变化的空间。限制原任务后，0.020091% 的免费方向选择仅剩不超过 0.000840%。")
extras[17]=r"""
#v(18pt)
#text(size:11pt,fill:teal,weight:"bold")[G8 留出两片的局部净节省 · 四点分别列示]
#v(8pt)
#table(columns:5, align:(left, right, right, right, right),[LB 片名],[QP22],[QP27],[QP32],[QP37],
[FourPeople],[−0.00189%],[−0.00088%],[−0.00103%],[−0.00146%],
[RaceHorsesC],[0.01212%],[0.00499%],[0.00877%],[0.01507%])
"""
extras[18]=panel(("112 B","双中心整数系数"),("152 B","矩形局部暂存"),("0","新增跨 TU 状态"))
