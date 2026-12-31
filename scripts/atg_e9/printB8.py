from pathlib import Path
import sys,csv
base=Path.cwd();run=base/'runs/atg_e9_20261217'
source=(base/'scripts/atg_e9/print1.py').read_text().split('cover=r')[0]
exec(source)
header=header.replace('ATG · E8.5','E9 视频编码研究').replace('参考图条件与预测表示','独立短窗与多源预测复核').replace('09.2','09.12').replace('10.5pt,lang','10.8pt,lang')
def read(p):return list(csv.DictReader(p.open()))
series=read(md.parent/'results/atg_e9_20261217/part6/B8/prefix_curves.csv')
cover=r'''
#page(header:none,footer:none)[
#v(2mm)
#text(fill:accent,size:11pt,weight:"bold")[HHI　 /　 E9　 /　 2026.12.17]#h(1fr)#text(size:10pt,fill:accent)[独立短窗核验]
#v(4mm)#line(length:100%,stroke:1pt+accent)
#v(8mm)
#text(size:24pt,weight:"bold")[首帧占比与跨帧预测收益]
#v(4mm)
#text(size:12.6pt,fill:accent)[RitualDance　·　10 位　·　帧 256–263　·　LB_HIGH]
#v(9mm)
#block(width:100%,fill:rgb("#e7f3f2"),inset:13pt,radius:5pt)[
#grid(columns:(1fr,1fr),gutter:12pt,
[#text(size:21pt,weight:"bold",fill:accent)[−1.5502%]#linebreak() S8-12　·　八帧 6:1:1],
[#text(size:21pt,weight:"bold",fill:ink)[−1.5146%]#linebreak() S10-20　·　八帧 6:1:1])
]
#v(3mm)
#text(size:10.6pt)[相对独立重训练 Current。冻结路径整数写出，20 种模式、4 个 QP，共 80 份码流。各代解码器和独立构建的 S10 解码器完成逐帧核验。]
#v(10mm)
#text(size:12pt,weight:"bold")[同一完整码流的前缀　·　相对 Current 的 6:1:1 节省幅度]
#v(4mm)
#block(width:100%,height:145pt)[
'''
for level in [.8,1.,1.2,1.4,1.6]:
    y=8+(1.6-level)*125
    cover+=f'#place(top+left,dx:2pt,dy:{y-5:.1f}pt,text(size:8pt)[{level:.1f}%])\n'
    cover+=f'#place(top+left,dx:40pt,dy:{y:.1f}pt,line(length:365pt,stroke:0.5pt+faint))\n'
for i in range(8):
    cover+=f'#place(top+left,dx:{37+52*i}pt,dy:116pt,text(size:9pt)[{i+1}])\n'
for name,shade in [('E85-M','ochre'),('S10-20','ink'),('S8-12','accent')]:
    pts=sorted(((int(z['frames']),-float(z['bd_611_pct']))for z in series if z['method']==name))
    assert len(pts)==8
    for j,(k,val) in enumerate(pts):
        x,y=40+(k-1)*52,8+(1.6-val)*125
        if j:
            cover+=f'#place(top+left,dx:{x-52:.1f}pt,dy:{last:.2f}pt,line(end:(52pt,{y-last:.2f}pt),stroke:1.7pt+{shade}))\n'
        last=y
        cover+=f'#place(top+left,dx:{x-2.4:.1f}pt,dy:{y-2.4:.2f}pt,circle(radius:2.4pt,fill:{shade}))\n'
    cover+=f'#place(top+left,dx:413pt,dy:{y-6+(6 if shade=="ink"else -3 if shade=="accent"else 1):.2f}pt,text(size:8.8pt,fill:{shade},weight:"bold")[{name}])\n'
cover+=r'''#place(top+left,dx:424pt,dy:116pt,text(size:8.5pt)[帧数])
]
#text(size:10.6pt)[从同一八帧流中截取三帧时，首帧占 82.47% 的参考位数。取满八帧时降至 54.83%。各前缀共享事件，不能当成独立重复或正式全帧证据。]
#v(6mm)
#text(size:10.6pt,fill:ochre)[本阶段继续短窗研究，未启动正式全帧验证。]
#v(6mm)#line(length:100%,stroke:0.6pt+faint)
#v(2mm)
#text(size:9.5pt,fill:accent)[独立片名与计时　　主动修正的净代价　　等价解码与证据边界]
]
'''
arr=[]
for name,cuts in [('15_ritual.md',['二　首帧为何影响短窗推断','三　同条件解码时间']),('14_signalling.md',['三　短窗核验']),('16_review.md',['二　怎样选择测试版','四　脚本需求交接单'])]:
    s=(md/name).read_text()
    s=s.replace('```text','').replace('```','')
    for i in range(1,8):s=s.replace('\n'+str(i)+'. ','\n\n**'+str(i)+'**　')
    tmp=temp/name;tmp.write_text(s)
    z=to_typst(tmp)
    for lab in cuts:z=z.replace('== '+lab,'#pagebreak(weak:true)\n== '+lab)
    arr.append(z)
compile_file('E9-B8',cover+'\n#pagebreak()\n'.join(arr))
doc=pdf.open(out/'E9-B8.pdf')
for j,page in enumerate(doc):
    print(j+1,len(page.get_text()),page.get_text().splitlines()[2][:26])
    page.get_pixmap(matrix=pdf.Matrix(1,1)).save(str(temp/f'b8-{j+1}.png'))
