from fields import *
mods={'V':'参考图亮度及未配准纹理','R':'参考图结构标签','M':'运动场及运动配准','G':'参考图关系与质量描述','P':'当前语法路径与块形状','H':'跨语法历史','S':'空间邻块结构和接触','F':'邻块频域与填充','A':'概率内部状态额外读出','K':'当前系数编码进度','X':'运动配准采样','C':'W1 在线校准'}
N='PHSFAK';T='VRMG'
items=[];pairs=[]
def pair(name,left,right,label,detail=''):
 pairs.append(dict(pair=name,candidate=left,reference=right,effect=label,note=detail))
def method(group,label,what,model,train,mask='',history='',version='',block=''):
 i=len(items)
 stage=next(a for j,a in [(12,'P0'),(20,'P1'),(40,'P2'),(48,'P3'),(58,'P4')] if i<j)
 tag=f'{i:02d}_{label}'
 g=['Current','VRM-L','W1','J3-Add'][group]
 name=block or ('M1'if history.startswith('prod')else 'parent'if history.startswith('old')else 'Current'if not group else 'proposed')
 if history:marker=version
 else:marker='0x%04X'%(0xce00+i)
 if not history:banner=f'E10-M1-AB1 id={i:02d} group={group} run={tag}'
 else:banner={'ref':'TS_FIXED_PREDICTOR=current','prod1':'group=1 model=VRM-L-M1','prod2':'group=2 model=W1','prod3':'group=3 model=J3-Add-M1','old1':'group=1 model=VRM-L','old3':'group=3 model=J3-Add'}[history]
 items.append(dict(id=i,stage=stage,run=tag,group=group,model=g,purpose=what,source=name,macro='absent' if i==0 else str(group),train=train,addresses=model,remove=mask or 'none',existing=history or 'none',sps=marker,identity= banner,points=16))
 return i
method(0,'ref','全局基准','原始重训练','冻结',history='ref',version='none')
for g,n,v in [(1,'vrm_m1','0xA301'),(2,'w1','0x5D01'),(3,'j3_m1','0xB501')]:
 method(g,n,'交付版本','M1'if g!=2 else'W1','冻结',history='prod'+str(g),version=v)
for g,mid in [(1,'0xA201/0xA211'),(3,'0xB401/0xB421')]:
 method(g,f'g{g}_old','微调前版本','原版','冻结',history='old'+str(g),version=mid)
for key,name,fit in [('sample','仅统一选图及配准','冻结原权值'),('lb','只用 LB 再拟合','M1-LB'),('mix','混合拟合，保留原地址','M1-mix 固定地址')]:
 for g in (1,3):method(g,f'g{g}_{key}',name,'原版地址+统一采样',fit)
for i in range(1,12):pair('R%02d'%i,i,0,'对 Current 的总效果')
for g in (1,3):
 j=(g-1)//2;o,s,l,w=[v+j for v in [4,6,8,10]]
 for key,a,b,label in [('total',g,o,'M1 对旧版'),('sample',s,o,'统一选图与运动基线规则的合计改动'),('refit',l,s,'LB 固定地址再拟合'),('mix',w,l,'在同一拟合流程中换用混合训练配方'),('weights',w,s,'固定地址更新权值的总效果'),('exchange',g,w,'开放每表一位替换并联合重估的增量')]:
  pair(f'G{g}_{key}',a,b,label)
pair('deploy_32',3,2,'选择组 3 代替组 2 的整包差异','含架构、训练与信息差异')
pair('deploy_31',3,1,'选择组 3 代替组 1 的整包差异','含架构、训练与信息差异')
def zp(g,label,desc,mask='',train='Z 重训'):
 return method(g,'z'+str(g)+'_'+label,desc,['','M1','W1','M1'][g]+' 固定结构',train,mask)
def drop(g,k,f):
 i=zp(g,'no_'+k.lower(),'去除'+mods[k],k)
 pair(f'Z{g}_drop_{k}',f,i,'有其他信息时增加'+mods[k])
 return i
zp(3,'base','同构公共底座',T+N)
zp(3,'temporal','同构仅时域',N)
zp(3,'local','同构仅非时域',T)
zp(3,'full','同构全量')
for name,x,y,detail in [('T',13,12,'时域单独增加'),('N',14,12,'非时域单独增加'),('T_given_N',15,14,'已有非时域时增加时域'),('N_given_T',15,13,'已有时域时增加非时域'),('joint',15,12,'同构联合效果'),('Z3_bridge',15,3,'组 3 重训与原交付差异')]:
 pair(name,x,y,detail)
for k in T:drop(3,k,15)
for k in N:drop(3,k,15)
assert len(items)==26
g1=zp(1,'full','组 1 同构全量');pair('Z1_bridge',g1,1,'组 1 重训与原交付差异')
for k in T:drop(1,k,g1)
g2=zp(2,'full','组 2 同构全量');pair('Z2_bridge',g2,2,'组 2 重训与原交付差异')
for k in N:drop(2,k,g2)
i=method(2,'w1_static','W1 原权值关闭校准','W1 固定结构','冻结原权值','C')
pair('W1_cal',2,i,'交付模型对在线校准的直接依赖')
drop(2,'C',g2)
assert len(items)==40
for name,label,addr in [('dist','候选仅开放 t12、t29','D'),('dist_pair','候选再开放 t27','D+t27'),('no_pair','只禁止 t27 参与替换','ALL-t27')]:
 for g in (1,3):
  method(g,f'g{g}_{name}',label,addr,'M1-mix 受限换位')
for g in (1,3):
 j=(g-1)//2
 for key,c,b,label in [('dist',40+j,10+j,'开放两种距离'),('pair',42+j,40+j,'距离之外开放同侧或跨侧判断'),('other',g,42+j,'开放其余参考条件的联合增量'),('pair_last',g,44+j,'其余条件可用时允许 t27 参加搜索')]:
  pair(f'G{g}_pool_{key}',c,b,label,'同预算重新选择地址及权值')
drop(1,'X',g1);drop(3,'X',15)
assert len(items)==48
for k in T+N:
 i=zp(3,'only_'+k.lower(),'只给公共底座增加'+mods[k],(T+N).replace(k,''))
 pair(f'Z3_only_{k}',i,12,'单独开放'+mods[k],'与相同底座比较，含混合条件的位仍受约束')
assert len(items)==58
byid={i['id']:i for i in items}
for p in pairs:
 p['stage']=max(byid[p['candidate']]['stage'],byid[p['reference']]['stage'])
 p['candidate']=byid[p['candidate']]['run'];p['reference']=byid[p['reference']]['run']
 assert p['candidate']!=p['reference']
assert len({p['pair'] for p in pairs})==len(pairs)
assert len({p['run']for p in items})==len(items)
assert len({p['sps']for p in items})==len(items)
write('methods.csv',items);write('contrasts.csv',pairs)
tests=read(R/'catalog.csv');previous={(u['method'],u['case']):u for u in read(R/'streams.csv')}
tasks=[]
for row in items[:12]:
 for t in tests:
  old=previous.get((row['existing'],t['case']),{})
  tasks.append(dict(run=row['run'],config=t['config']+'_HIGH',seq=t['sequence'],start=t['start'],frames=t['frames'],step=1,ip=t['ip'],qp=t['qp'],ref_stream_sha256=t['source'],expected='reuse_check'if old else 'new',prior_stream_sha256=old.get('stream',''),case=t['case']))
assert len(tasks)==192 and sum(bool(x['prior_stream_sha256'])for x in tasks)==96
write('p0_points.csv',tasks)
masks=[];mf=read(D/'table_bits.csv')
for row in items:
 if row['train']!='Z 重训':continue
 for t in mf:
  if t['group']!=str(row['group']):continue
  dropbits=sum((1<<k)for k in range(6)if set(t['b'+str(k)].split('@')[1])&set(row['remove']))
  if dropbits:masks.append(dict(run=row['run'],family=t['family'],local_table=t['local_table'],array=t['array'],array_index=t['array_index'],drop_mask=dropbits,keep_mask=63^dropbits))
assert all(0<int(r['drop_mask'])<64 for r in masks)
print('methods',len(items),'pairs',len(pairs),'P0',len(tasks),'available',sum(bool(x['prior_stream_sha256']) for x in tasks),'nonzero masks',len(masks))
print([(r['id'],r['run']) for r in items])
