from port11 import *
def make():
 z=src('paper10.py')
 start=z[:z.index(' intro=')]
 middle=z[z.index(' def put1('):z.index(" put1('BENDS'")]
 end=z[z.index(" put1('BVI'"):]
 template=names(new(start+''' text='\\n\\n'.join((lab11/(k+'11.md')).read_text().strip()for k in ('intro','theory','process','ending')).replace('；','。')
'''+middle+''' dev=[]
 for tag,tiny,key,span in [('S00_4','0','4',3),('S00_8','0','8',3),('S00_8','0','8',2),('S00_8','0','8',1),('S10_8','1','8',3),('B10_4','1','4',3),('B10_8','1','8',3),('B10_8','1','8',2),('B10_8','1','8',1)]:
  row=[find('quick_score',code=tag,tiny=tiny,shift=span,cfg=c)for c in ('LB','RA')]
  dev.append([tag,'八位'if tiny=='0'else '四位','保留'if tag.startswith('S00')else '移除',key,1<<span]+[fmt(r['total'])for r in row]+[sum(int(r['wins'])for r in row)])
 put1('DEVELOP',grid('代号 基础位宽 原校准 新增尾数位 更新间隔 LB RA 胜点',dev))
'''+end)).replace('tab10(','tab11(').replace('pub10/','pub11/').replace('report10','report11').replace("startswith('Scale')","startswith('Pulse')")
 template=template.replace(' def put1(key,x):',' text=text.replace("前两种基础结构各自使用自己的拟合结果。","S00 与 S10 取八位基础拟合结果，B10 以四位基础重新拟合。S10 对照用于检验把八位基础的校准参数转给四位基础的效果。")\n def put1(key,x):')
 exec(compile(template,'report','exec'),dict(__name__='__main__'))
if __name__=='__main__':make()

