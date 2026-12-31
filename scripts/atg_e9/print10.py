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
source=source.replace('E9.3','E9.8').replace('块尺度与语法计算分配','多源观测与联合预测').replace('−2.0129%','−2.2500%').replace('−1.0027%','−1.0593%').replace('S3-8 对重训练','S8-12 对重训练')
source=source.replace('("S2 中档",1.96992,ink),("S3-8",2.01291,accent),("S3-9",2.08503,ochre)','("S3-8",2.01291,ink),("S8-10",2.09003,accent),("S8-12",2.25000,ochre)')
source=source.replace('以同轮 Current 为 100%，S3-8 三帧与 32 帧组分别为 104.57% 与 104.55%。S3-9 为 104.82% 与 105.09%。两档均有低 QP 点超过 107%。','高档融合相对 E85-M 再省 1.15676%，相对 S3-8 再省 0.24208%。32 帧组解码时间为 Current 的 108.22%，尚未达到 105%。上述曲线为固定决策整数写出，原生编码单点另列。')
source=source.replace('第一章　模型与实验　　　　第二章　构建与预检','第一章　诊断　　第二章　融合与代价　　第三章　构建与预检')
source=source.replace('E9.8','E9.9').replace('多源观测与联合预测','按节点分配预测计算').replace('−2.2500%','−2.2050%').replace('−1.0593%','−1.0475%').replace('S8-12 对重训练','S9-14 对重训练')
source=source.replace('("S8-10",2.09003,accent),("S8-12",2.25000,ochre)','("S9-14",2.20501,accent),("S8-12",2.25000,ochre)')
source=source.replace('高档融合相对 E85-M 再省 1.15676%，相对 S3-8 再省 0.24208%。32 帧组解码时间为 Current 的 108.22%，尚未达到 105%。上述曲线为固定决策整数写出，原生编码单点另列。','S9-14 对 E85-M 再省 1.11135%。32 帧组解码时间从同轮 S8-12 的 108.48% 降到 105.87%，仍高于 105%。给出单子流区间价格误差的紧界，并记录原生编码和重建检查。')
source=source.replace('第一章　诊断　　第二章　融合与代价　　第三章　构建与预检','准入与计数　　有限区间界　　码率与时间　　构建与预检')
source=source.replace('E9.9','E9.10').replace('按节点分配预测计算','按前缀选择观测范围').replace('−2.2050%','−2.1617%').replace('−1.0475%','−1.0417%').replace('S9-14 对重训练','S10-18 对重训练')
source=source.replace('("S9-14",2.20501,accent)','("S10-18",2.16174,accent)')
source=source.replace('S9-14 对 E85-M 再省 1.11135%。32 帧组解码时间从同轮 S8-12 的 108.48% 降到 105.87%，仍高于 105%。给出单子流区间价格误差的紧界，并记录原生编码和重建检查。','S10-18 相对 E85-M 再省 1.06767%。S10-18 和 S10-20 的同批四个 32 帧点的 CPU 时间为 Current 的 105.58% 和 105.07%。单点回退及独立性限制见报告。')
source=source.replace('准入与计数　　有限区间界　　码率与时间　　构建与预检','条件信息　　观测范围　　实测与代价　　编译与预检')
exec(source)
header=header.replace("09.2","09.10").replace("ATG · E8.5","ATG · E9.10").replace("size:10.5pt,lang","size:10.55pt,lang")
arr=[]
for name,cuts in [('12_stencil.md',['二　信息可用性和实现','三　独立增量与不可获益的情况','四　调用结构和原生解码时间']),('13_build.md',['三　脚本需求交接单'])]:
    s=(md/name).read_text()
    if name=='12_stencil.md':s=s.split('## 五　脚本需求交接单')[0]
    s=s.replace('```text','').replace('```','')
    if name=='13_build.md':s=s.replace('\n程序','\n\n程序').replace('运行名|运行选择','运行名|运行选择')
    for i in range(1,8):s=s.replace('\n'+str(i)+'. ','\n\n**'+str(i)+'**　')
    tmp=temp/name;tmp.write_text(s)
    z=to_typst(tmp)
    for lab in cuts:z=z.replace('== '+lab,'#pagebreak(weak:true)\n== '+lab)
    if name=='12_stencil.md':z=z.replace('另对 BasketballPass',' #pagebreak(weak:true)\n== 编码端快速核验\n\n另对 BasketballPass')
    arr.append(z)
compile_file('E9-S10',cover+'\n#pagebreak()\n'.join(arr))
doc=pdf.open(out/'E9-S10.pdf')
for j,page in enumerate(doc):
    print(j+1,len(page.get_text()),page.get_text().splitlines()[2:3])
    page.get_pixmap(matrix=pdf.Matrix(1,1)).save(str(temp/f's10-{j+1}.png'))
