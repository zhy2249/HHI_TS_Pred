from pathlib import Path as P
import os
p=P(os.environ['B15']);s=(p/'render.py').read_text()
a=s.index('front+=r');b=s.index('def cv(md)')
s=s[:a]+'''front+=(F/'cover.typ').read_text()\n'''+s[b:]
s=s.replace('TQ15','TQ16').replace('tq15','tq16').replace('同价联合表示与互补重建','面向可恢复选择的变换基设计').replace('等价类和选择代价','变换基与 DQ 状态').replace('==20','==21').replace("'13.5pt'","'13.1pt'").replace("'1.03em'","'0.94em'").replace("b[2]>551","b[2]>553").replace("return s.replace(","return s.replace('parallel X_i - V^top Y_i H parallel','norm(X_i - V^top Y_i H)').replace('parallel z parallel','norm(z)').replace('parallel X - hat(r) parallel','norm(X - hat(r))').replace(")
P('render.py').write_text(s)
t=(p/'charts.py').read_text().split('extras={\n')[0]
P('charts.py').write_text(t)
