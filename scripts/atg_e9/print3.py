from pathlib import Path
import sys
base=Path.cwd();run=base/'runs/atg_e9_20261217'
source=(base/'scripts/atg_e9/print1.py').read_text()
source=source.split('arr=[]')[0]
source=source.replace('E9.2','E9.3').replace('参考图条件与预测表示','块尺度与语法计算分配').replace('从完整条件模型到可部署的整数响应表','冻结实现、双基线复核与关键代价')
source=source.replace('−1.9699%','−2.0129%').replace('−1.0038%','−1.0027%').replace('S2 中档对重训练','S3-8 对重训练')
source=source.replace('("S2 轻量",1.79716,accent),("S2 中档",1.96992,accent),("S2 高收益",2.12776,ochre)','("S2 中档",1.96992,ink),("S3-8",2.01291,accent),("S3-9",2.08503,ochre)')
source=source.replace('S2 中档的三帧和 32 帧计时分别为 104.93% 和 104.54%。个别高负荷点仍超过 105%。本报告单列了硬件依赖、原生点、成本干预和证据限制。','以同轮 Current 为 100%，S3-8 三帧与 32 帧组分别为 104.57% 与 104.55%。S3-9 为 104.82% 与 105.09%。两档均有低 QP 点超过 107%。')
source=source.replace('第一章　条件建模　　第二章　时间信息　　第三章　实现与标准化观察','第一章　模型与实验　　　　第二章　构建与预检')
exec(source)
header=header.replace("09.2","09.3").replace("ATG · E8.5","ATG · E9.3").replace("size:10.5pt,lang","size:11.2pt,lang").replace("size:8.6pt)\\n#show table","size:9.1pt)\\n#show table").replace("leading:0.78em","leading:0.84em")
arr=[]
for name,cuts in [('06_relative.md',['二　按语法决定计算量','三　对照与结果','四　计时和部署边界']),('05_build.md',['二　模式和运行','三　脚本需求交接单'])]:
    s=(md/name).read_text()
    if name=='06_relative.md':s=s.split('## 三　脚本需求交接单')[0]
    s=s.replace('```text','').replace('```','')
    if name=='05_build.md':s=s.replace('\n程序','\n\n程序').replace('运行名|运行选择','运行名|运行选择')
    for i in range(1,8):s=s.replace('\n'+str(i)+'. ','\n\n**'+str(i)+'**　')
    tmp=temp/name;tmp.write_text(s)
    z=to_typst(tmp)
    for lab in cuts:z=z.replace('== '+lab,'#pagebreak(weak:true)\n== '+lab)
    arr.append(z)
compile_file('E9-S3',cover+'\n#pagebreak()\n'.join(arr))
doc=pdf.open(out/'E9-S3.pdf')
for j,page in enumerate(doc):
    print(j+1,len(page.get_text()),page.get_text().splitlines()[2:3])
    page.get_pixmap(matrix=pdf.Matrix(1,1)).save(str(temp/f's3-{j+1}.png'))
