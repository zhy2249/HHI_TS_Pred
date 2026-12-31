from pathlib import Path
import sys,csv
base=Path.cwd();run=base/'runs/atg_e9_20261217'
source=(base/'scripts/atg_e9/print1.py').read_text().split('cover=r')[0]
exec(source)
header=header.replace('ATG · E8.5','E9 视频编码研究').replace('参考图条件与预测表示','末位置与幅值继续概率').replace('09.2','09.13').replace('10.5pt,lang','10.8pt,lang')
def read(p):return list(csv.DictReader(p.open()))
d=md.parent/'results/atg_e9_20261217/part7'
g=read(d/'s13_means.csv')
times=read(d/'long13/means.csv')
cover=r'''
#page(header:none,footer:none)[
#v(2mm)
#text(fill:accent,size:11pt,weight:"bold")[HHI　 /　 E9.13　 /　 2026.12.17]#h(1fr)#text(size:10pt,fill:accent)[S13R1　短窗核验]
#v(4mm)#line(length:100%,stroke:1pt+accent)
#v(10mm)
#text(size:25pt,weight:"bold")[末位置与幅值继续概率]
#v(4mm)
#text(size:13pt,fill:accent)[从潜在尺度的条件方差到实际整数区间修正]
#v(8mm)
#block(width:100%,fill:rgb("#e7f3f2"),inset:14pt,radius:5pt)[
#grid(columns:(1fr,1fr),gutter:10pt,
[#text(size:21pt,weight:"bold",fill:accent)[−2.3014%]#linebreak() 七条 C/E　·　各 32 帧],
[#text(size:21pt,weight:"bold",fill:ink)[−1.6319%]#linebreak() RitualDance　·　八帧])
]
#v(3mm)
#text(size:10.6pt)[S13-22 对独立重训练 Current 的 6:1:1 BD-rate。固定路径整数写出，原生解码复核。两组短窗分别积分。]
#v(8mm)
#text(size:12pt,weight:"bold")[C/E 的 32 帧结果　·　压缩收益与解码开销]
#v(3mm)
#grid(columns:(20%,40%,40%),align:horizon,
 [#text(size:9pt)[版本]],[#text(size:9pt)[节省幅度　/　七条四点曲线]],[#text(size:9pt)[解码增时　/　四个工作点]]
)
#v(3mm)
'''
for k,v in [('E85-M','E85-M'),('S10-20','s10_pairLite'),('S13-24','s13_lite'),('S8-12','s8_fused_hi'),('S13-22','s13_high')]:
    val,=[-float(x['bd_611_pct']) for x in g if x['scope']=='CE32' and x['method']==v and x['reference']=='Current']
    cost,=[float(x['pct_Current'])-100 for x in times if x['method']==k]
    cover+=f'''#grid(columns:(20%,40%,40%),align:horizon,
 [#text(size:10pt)[{k}]],
 [#box(width:60%,height:10pt,fill:faint)[#place(left,block(width:{val*40:.4f}%,height:10pt,fill:accent))] #h(2pt)#text(size:9pt,fill:accent)[{val:.3f}%]],
 [#box(width:60%,height:10pt,fill:faint)[#place(left,block(width:{cost*7.5:.4f}%,height:10pt,fill:ochre))] #h(2pt)#text(size:9pt,fill:ochre)[+{cost:.2f}%]]
)
#v(3mm)
'''
cover+=r'''
#v(3mm)
#text(size:10.6pt)[码率和时间两栏均以重训练 Current 为基准，横条分别按 2.5% 与 13.33% 满量程绘制。CPU 时间按四个点的六轮中位数之和计算。]
#v(5mm)
#text(size:10.6pt,fill:ochre)[S13-24 在该计时组达到 105.28%。两个新档均未稳定控制在 105% 内。报告没有正式全帧结论。]
#v(7mm)#line(length:100%,stroke:.55pt+faint)
#v(3mm)
#text(fill:accent,size:9.6pt)[条件方差与合并代价　　　消融与重建复查　　　原生计时　　　运行与回退]
]
'''
arr=[]
for name,cuts in [('17_risk.md',['三　忽略门限','四　非空约束']),('18_spectrum.md',['二　校准','三　实现','四　短窗','五　计算','等价整数比较']),('19_build.md',['三　脚本需求'])]:
    s=(md/name).read_text()
    if name=='18_spectrum.md':s=s.split('## 六　脚本需求')[0]
    s=s.replace('```text','').replace('```','')
    for i in range(1,8):s=s.replace('\n'+str(i)+'. ','\n\n**'+str(i)+'**　')
    tmp=temp/name;tmp.write_text(s)
    z=to_typst(tmp)
    for lab in cuts:
        anchor=('=== 'if lab.startswith('等价')else'== ')+lab
        z=z.replace(anchor,'#pagebreak(weak:true)\n'+anchor)
    arr.append(z)
compile_file('E9-S13R1',cover+'\n#pagebreak()\n'.join(arr))
doc=pdf.open(out/'E9-S13R1.pdf')
for j,page in enumerate(doc):
    print(j+1,len(page.get_text()),page.get_text().splitlines()[2:3])
    page.get_pixmap(matrix=pdf.Matrix(1.14,1.14)).save(str(temp/f's13-{j+1}.png'))
