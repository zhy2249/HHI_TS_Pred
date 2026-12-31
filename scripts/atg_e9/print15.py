from pathlib import Path
import sys,csv
base=Path.cwd();run=base/'runs/atg_e9_20261217'
exec((base/'scripts/atg_e9/print1.py').read_text().split('cover=r')[0])
header=header.replace('ATG · E8.5','E9 视频编码研究').replace('参考图条件与预测表示','旁路余数与因果符号关系').replace('09.2','09.15').replace('10.5pt,lang','11.1pt,lang')
header=header.replace('固定决策与重建','固定决策整数重放')
body=(md/'23_bypass.md').read_text().replace('```text','').replace('```','')
for j in range(1,8):body=body.replace('\n'+str(j)+'. ','\n\n**'+str(j)+'**　')
dest=temp/'23_bypass.md';dest.write_text(body)
z=to_typst(dest)
for mark in ['二　余数','三　从符号','四　频率','五　实际','六　收益','七　脚本']:
    z=z.replace('== '+mark,'#pagebreak(weak:true)\n== '+mark)
compile_file('E9-S15',z)
doc=pdf.open(out/'E9-S15.pdf')
for j,page in enumerate(doc):
    print(j+1,len(page.get_text()),page.get_text().splitlines()[2:3])
    page.get_pixmap(matrix=pdf.Matrix(1.11,1.11)).save(str(temp/f's15-{j+1}.png'))
