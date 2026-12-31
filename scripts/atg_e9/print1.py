"""Build the Chinese reading copy of the first E9 research checkpoint."""
from pathlib import Path
import sys
base=Path.cwd();run=base/'runs/atg_e9_20261217'
style=(base/'scripts/atg_e85/render.py').read_text().split('files=sorted(md.glob(')[0]
style=style.replace('base=Path(__file__).resolve().parents[2]','base=Path.cwd()').replace("atg_e85'","atg_e9'")
style=style.replace("cover=Path(__file__).with_name(\"front.typ\").read_text()","cover=''")
style=style.replace("E8.5 低复杂度跨语法概率预测","E9 参考图条件与预测表示").replace('低复杂度跨语法概率预测 #h','参考图条件与预测表示 #h').replace('08.5','09.2').replace('2026.12.16','2026.12.17').replace('if name=="E85" and','if name=="E9-S2" and')
exec(style)
cover=r'''
#page(header:none,footer:none)[
#v(3mm)
#text(fill:accent,size:11pt,weight:"bold")[HHI　 /　 E9.2　 /　 2026.12.17]
#v(5mm)#line(length:100%,stroke:1pt+accent)
#v(11mm)
#text(size:25pt,weight:"bold")[参考图条件与预测表示]
#v(4mm)
#text(size:13pt,fill:accent)[从完整条件模型到可部署的整数响应表]
#v(10mm)
#block(width:100%,fill:rgb("#e7f3f2"),inset:14pt,radius:5pt)[
#grid(columns:(1fr,1fr),gutter:10pt,
[#text(size:21pt,weight:"bold",fill:accent)[−1.9699%]#linebreak() 七条 C/E　·　各 32 帧],
[#text(size:21pt,weight:"bold",fill:ink)[−1.0038%]#linebreak() 两条 B　·　各三帧])
]
#v(4mm)
#text(size:10pt)[S2 中档对重训练 Current 的 6:1:1 BD-rate。固定路径整数写出，独立原生解码核验。两组样本的时长与内容不同。]
#v(9mm)
#text(size:12pt,weight:"bold")[七条 C/E 各 32 帧　·　相同参考下的码率节省]
#v(5mm)
#for (name,v,clr) in (("E85-M",1.10693,ink),("S2 轻量",1.79716,accent),("S2 中档",1.96992,accent),("S2 高收益",2.12776,ochre)) {
 grid(columns:(22%,59%,19%),align:horizon,
  text(size:10pt)[#name],block(fill:rgb("#e9eff1"),width:100%,height:11pt)[
  #place(left,block(fill:clr,width:(v/2.5)*100%,height:11pt))
  #place(left,dx:60%,dy:-2pt,line(angle:90deg,length:15pt,stroke:1pt+rgb("#f4ab42")))
  ],align(right)[#text(size:10pt)[#v%]])
 v(3mm)
}
#text(fill:ochre,size:9.5pt)[竖线为 1.5% 研发参考。这里没有正式 B/C/E 全帧结果。]
#v(8mm)
#text(size:10.7pt)[S2 中档的三帧和 32 帧计时分别为 104.93% 和 104.54%。个别高负荷点仍超过 105%。本报告单列了硬件依赖、原生点、成本干预和证据限制。]
#v(9mm)#line(length:100%,stroke:.55pt+faint)
#v(3mm)
#text(fill:accent,size:9.7pt)[第一章　条件建模　　第二章　时间信息　　第三章　实现与标准化观察]
]
'''.replace('name,v,clr','name,q,clr').replace('(v/2.5)','(q/2.5)').replace('[#v%]','[#q%]')
arr=[]
for name,cuts in [('02_geometry.md',['四　压缩成有限个可直接索引的响应表']),('03_temporal.md',['三　概率更新和信令','五　原生单点与一致性']),('04_dependence.md',['二　依赖与替代'])]:
 z=to_typst(md/name)
 for lab in cuts:z=z.replace('== '+lab,'#pagebreak(weak:true)\n== '+lab)
 arr.append(z)
compile_file('E9-S2',cover+'\n#pagebreak()\n'.join(arr))
doc=pdf.open(out/'E9-S2.pdf')
for j,page in enumerate(doc):print(j+1,len(page.get_text()),page.get_text().splitlines()[2][:24])

