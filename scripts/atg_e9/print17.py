from pathlib import Path
import sys,csv
base=Path.cwd();run=base/'runs/atg_e9_20261217'
exec((base/'scripts/atg_e9/print1.py').read_text().split('cover=r')[0])
header=header.replace('ATG · E8.5','E9 视频编码研究').replace('参考图条件与预测表示','高密度区域的预测开销').replace('09.2','09.17').replace('10.5pt,lang','10.7pt,lang')
header=header.replace('固定决策与重建','既有短窗测试归档')
body=(md/'27_close.md').read_text().replace('```text','').replace('```','')
for j in range(1,8):body=body.replace('\n'+str(j)+'. ','\n\n**'+str(j)+'**　')
dest=temp/'27_close.md';dest.write_text(body)
z=to_typst(dest)
for mark in ['二　为何','三　压缩率','四　实际','五　结论','六　脚本']:
    z=z.replace('== '+mark,'#pagebreak(weak:true)\n== '+mark)
compile_file('E9-S17',z)
doc=pdf.open(out/'E9-S17.pdf')
for j,page in enumerate(doc):
    print(j+1,len(page.get_text()),page.get_text().splitlines()[2:3])
    page.get_pixmap(matrix=pdf.Matrix(1.11,1.11)).save(str(temp/f's17-{j+1}.png'))
