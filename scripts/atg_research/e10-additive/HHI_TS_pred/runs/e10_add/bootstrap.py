from pathlib import Path as P
import sys,re
old=P(sys.argv[1])
script=(old/'clinic.py').read_text()
script=script[:script.index('methods=')]+'''previous=R.parents[3]/'e10-light/HHI_TS_pred/runs/e10_light'
desc=json.loads(P('variant.json').read_text())
ds=R/desc['ds']; plan=desc['plan']
methods={'cur':('Current',previous/'V1/CE32/points.csv',None),
'g1':('bal',previous/'V1/CE32/points.csv',previous/'V1/streams/bal'),
'g2':('W1',dw/'primary_points.csv',x102/'W1/streams/slow'),
'old3':('deep',du/'Study/U3_points.csv',root/'U3/streams/deep'),
'g3':(plan,ds/'CE32/points.csv',ds/'streams'/plan)}
'''+script[script.index('ind={'):]
script=script.replace("g3='6D01'","g3='%04X'%desc['id'],old3='6D01'").replace("('old1','g1'),('old2','g2'),",'')
script=script.replace("v['status']=='replay_decoded'","v['status']=='replay_decoded'")
script=script.replace("max_workers=4","max_workers=3").replace("ThreadPoolExecutor(4)","ThreadPoolExecutor(3)")
script=script.replace("if m in ids:assert 'identity=0x'+ids[m] in txt,(m,k,txt[:190])","if m in ids:assert 'identity=0x'+ids[m] in txt,(m,k,txt[:190])")
P('clinic.py').write_text(script)
