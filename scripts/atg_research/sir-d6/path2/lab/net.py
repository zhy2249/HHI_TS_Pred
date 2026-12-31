from common import *
def cost():
 val=take('delay');cost={x['i']:x for x in take('edge_u')if x['formula']=='gap_prob'}
 fp={x['i']:x for x in take('keycheck_select')};base={x['i']:x for x in load('quant_points_select')if x['label']=='shift'}
 info=[]
 for r in val:
  i=r['i'];c=co[i];assert r['money']==c['bits'] and r['tail_count']==fp[i]['n']
  assert abs(float(r['sign567'])-float(fp[i]['host']))<1e-5
  raw=float(r['unmodified567']);q=float(r['unmodified8']);g=100/int(c['bits'])
  assert abs((raw-q)*g-float(base[i]['gain']))<1e-6
  a=float(cost[i]['delta']);b=a+g*(float(r['sign8'])-float(r['sign567']))
  t=g*float(r['loss567']);u=g*float(r['loss8']);h=g*int(c['frames'])
  info.append(dict(i=i,seq=c['seq'],cfg=c['cfg'],qp=c['qp'],frames=c['frames'],signs=r['tail_count'],direct567=a,loss567=t,net567=a-t,directS=b,lossS=u,netS=b-u,budget=(b-u)/h,onebyte=h*8,with8=b-u-8*h,add567=a-t+float(base[i]['baseline']),addS=b-u+float(base[i]['total'])))
 export('delay_cost',info);roll=report(info,list(info[0])[6:],[]);export('delay_cost_total',roll)
 for cfg in ['LB','RA']:
  z=[x for x in info if x['cfg']==cfg]
  print(cfg,[(k,round(next(r[k]for r in roll if r['cfg']==cfg),5),sum(v[k]>0 for v in z))for k in ('direct567','loss567','net567','directS','lossS','netS','with8')])
if __name__=='__main__':cost()
