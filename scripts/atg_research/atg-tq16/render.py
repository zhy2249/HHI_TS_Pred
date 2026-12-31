from pathlib import Path as P
import sys,re,subprocess,os
sys.path.insert(0,str(P.home()/'.codex/worktrees/atg-e5/HHI_TS_pred/runs/atg_e5_20261215/typesetting'))
import typst,pypandoc,pymupdf as pdf
F=P(__file__).resolve().parent;doc=P(os.environ['U'])/'docs/experiments/atg_tq16';output=F/'TQ16.pdf';pandoc=P(pypandoc.__file__).parent/'files/pandoc'
front=(P(os.environ['D'])/'report.typ').read_text().split('#page(header:none')[0]
front=front.replace('量化字分层与重建几何','面向可恢复选择的变换基设计').replace('TQ7','TQ16').replace('整数反量化与闭环验证','变换基与 DQ 状态').replace('实验报告','理论与历史轨迹分析').replace('11.7pt','13.1pt')
front=front.replace('9.7pt','10.8pt').replace('0.82em','0.94em').replace('font:("Libertinus Serif","Noto Sans CJK SC")','font:("Noto Sans CJK SC","Libertinus Serif")')
front=front.replace('2026.12.21','2026.12.22')
front+=(F/'cover.typ').read_text()
def cv(md):
 t=subprocess.run([pandoc,'-f','markdown+tex_math_dollars','-t','typst','--wrap=none'],input=md.read_text(),text=True,capture_output=True,check=True)
 if t.stderr:print(md.name,t.stderr[:160])
 s=re.sub(r'^<[^<>]+>\n','',t.stdout,flags=re.M)
 return s.replace('parallel X_i - V^top Y_i H parallel','norm(X_i - V^top Y_i H)').replace('parallel z parallel','norm(z)').replace('parallel X - hat(r) parallel','norm(X - hat(r))').replace('dot.circle','⊙').replace('parallel u parallel','norm(u)').replace('parallel B u parallel','norm(B u)').replace('parallel B^top sigma parallel','norm(B^top sigma)')
from charts import extras,base
front+=base
files=sorted(doc.glob('[0-9]*.md'));assert len(files)==21
content=front+''.join('\n#pagebreak(weak:true)\n'+cv(q)+extras.get(int(q.name[:2]),'') for q in files)
(F/'report.typ').write_text(content)
try:typst.compile(str(F/'report.typ'),output=str(output),font_paths=[str(P.home()/'.local/share/fonts')])
except Exception as e:print(getattr(e,'diagnostic',str(e))[:860]);raise
a=pdf.open(output)
for i,p in enumerate(a):
 blk=[b for b in p.get_text('blocks')if 42<b[1]<795]
 bad=[(int(b[2]),b[4][:18])for b in blk if b[2]>553 or b[0]<40]
 print(i+1,len(p.get_text()),blk[0][4][:12].strip()if blk else None,round(max([b[3]for b in blk]+[0])),bad)
 if True:p.get_pixmap(matrix=pdf.Matrix(1,1)).save(str(F/f'page{i+1}.png'))
print(len(files),len(a),len(a.get_toc()))
