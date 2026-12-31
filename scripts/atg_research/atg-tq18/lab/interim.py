from runner import *
p=root/'lab/portable.py'
z=p.read_text().replace("'mean','timing','times','rounds','change'","'mean','change'").replace("len(pts)==72 and len(fr)==1656","len(pts)==24 and len(fr)==96")
z=z[:z.index(" times=read")] + """ for a in read(root/'reference/mean.csv'):
  curves=[x for x in read(root/'reference/curves.csv')if x['cfg']==a['cfg'] and x['mode']==a['mode'] and x['ref']==a['ref']]
  assert len(curves)==2
  for k in r.led.BD:assert abs(stat.mean(float(v[k]) for v in curves)-float(a[k]))<1e-9
  print(a['cfg'],a['mode'],a['ref'],*(round(float(a[k]),5) for k in r.led.BD))
 print('Verified 24 AI native points and 96 frame records. No video invoked.')
if __name__=='__main__':check()
"""
(root/'lab/portable_ai.py').write_text(z)
s=(root/'USAGE.md').read_text().replace('72 个编码点','24 个 AI 编码点').replace('lab/portable.py','lab/portable_ai.py')
s=s.replace('先看','本包为 AI 阶段，LB 和 RA 仅提供测试入口与计划。先看')
(root/'USAGE_AI.md').write_text(s)
source=(root/'lab/pack.py').read_text().replace('TQ18-engineering.zip','TQ18-AI-engineering.zip').replace('USAGE.md','USAGE_AI.md').replace('portable.py','portable_ai.py')
source=source[:source.index("   for p in sorted((root/'tables')")]+source[source.index(" with tempfile."):]
(root/'lab/pack_ai.py').write_text(source)
subprocess.run([sys.executable,'pack_ai.py','final'],cwd=root/'lab',check=True)
