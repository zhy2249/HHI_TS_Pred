from combine import *
def include():
 m=get('x7_mode')[0]
 def aux(k):return get(k)if (tables/(k+'.csv')).is_file()else[]
 ti=idx(aux('x7_time'),'id','cfg');read0=idx(get('x7_cost'),'cfg')
 q=idx(get('x7_direct'),'ref','cfg','window')
 row=dict(number='FD2-X7',id='X7',role=m['role'],parent='',mode=211,sps=m['sps'],definition=m['detail'],layout=meta_route(m),Q=0)
 for c in cfgs:
  a=q['Current',c,'main'];b=q['Current',c,'hold'];k=read0[c,]
  row.update({c+'_'+k0:r0 for k0,r0 in dict(bd=a['bd_611_pct'],wins=a['wins'],hold=b['bd_611_pct'],hold_wins=b['wins'],cpu=ti.get(('X7',c),{}).get('ratio',''),method='FD2+2',refcpu='',hits=k['tables_used'],weights_B=k['weight_B'],loads=k['per_regular'],peak=k['peak']).items()})
 tmp=get('catalog');assert list(row)==list(tmp[0])
 write(tables/'all_catalog.csv',tmp+[row]);shutil.copyfile(root/'plus/HHI/FD2-modes.csv',tables/'all_modes.csv')
def newsheet():
 import cells as x
 def rows0():
  out=[]
  for v in get('x7_direct'):
   out.append([v['ref'],'主窗'if v['window']=='main'else'补窗',v['cfg'],*[x.impact(v[f])for f in metrics],int(v['wins'])])
  return out
 x.sheet('12 X7 补测','X7 只把 N5 换为非时域表，其他五项采用联合表','模式 211，0xC8D3。观察过两套窗口后提出，两者均计作探索数据。独立程序的两轮同核复测见第 13 页。X7 的 220 张实际命中表占 7,616 B 权值。',['直接参考','窗口','配置','Y','U','V','6∶1∶1','节码点 / 8'],rows0(),[20,12,12,16,16,16,16,16],2)
 if (tables/'x7_time.csv').is_file():
  x.sheet('13 同程序复测','扩展程序的同核对照','每点两轮，顺序反转。原六项、X3 和 X7 使用同一个 211 模式版程序，读取各自码流。与第 1 页 210 模式版的计时分开。',['版本','配置','CPU 比','第一轮','第二轮','最差点','最差比','秒','参考秒'],[[q['id'],q['cfg'],*[x.clock(q[w])for w in ['ratio','first','second']],q['worst'],x.clock(q['peak']),x.qfloat(q['time']),x.qfloat(q['ref'])]for q in get('x7_time')],[14,12,17,17,17,35,15,12,12],2)
if __name__=='__main__':include()
