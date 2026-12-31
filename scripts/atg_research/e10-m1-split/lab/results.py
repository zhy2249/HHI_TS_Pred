from design import *
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
fields=['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']
rate_id={'ALL':'all','SIX':'six',**{i:i for i in mask if i!='Q'}}
def aggregate():
 led.self_test()
 rr=read('points');ix=db(rr,'group','case','name')
 outcomes=[];curves=[]
 prev=db(docs('er1/overview'),'method')
 mainrows=db(docs('ma1_cross/summary'),'model','candidate','reference','cfg')
 timing=db(docs('er1/timing'),'method','cfg')
 work=read('work')
 amounts=read('identity')
 def pair(g,c,x,y,role):
  ss=[];wins=0
  for name in ['BQMall','Johnny']:
   ks=sorted([k for k,a in cat.items()if a['config']==c and a['sequence']==name],key=lambda k:int(cat[k]['qp']))
   assert [cat[k]['qp']for k in ks]==['22','27','32','37']
   points=[]
   for k in ks:
    a,b=ix[str(g),k,x],ix[str(g),k,y]
    assert a['case']==b['case']
    wins+=int(a['bits'])<int(b['bits'])
    r=dict(qp=int(a['qp']),status='measured',test_record_status='pass',anchor_record_status='pass',test_rate_kbps=float(a['kbps']),anchor_rate_kbps=float(b['kbps']))
    for f in 'yuv':assert a[f]==b[f];r['test_psnr_'+f+'_db']=r['anchor_psnr_'+f+'_db']=float(a[f])
    points.append(r)
   v=led.sequence_result(points);assert v['status']=='complete'and not v['imputed_points']
   z={j:v[j]for j in fields};ss.append(z)
   curves.append(dict(group=g,mode=gt(g),cfg=c,seq=name,trial=x,reference=y,question=role,**z))
  d0={f:stats.mean(q[f]for q in ss)for f in fields}
  outcomes.append(dict(group=g,model=gt(g),cfg=c,trial=x,reference=y,question=role,**d0,BQMall=ss[0][fields[-1]],Johnny=ss[1][fields[-1]],wins=wins))
  return d0[fields[-1]]
 checks=[];summary=[];matrix=[]
 for g in [1,2,3]:
  a0=[q for q in amounts if int(q['group'])==g];assert len(a0)==16
  pieces=[q for q in work if int(q['group'])==g]
  table_count=[sum(int(r['tables'])for r in pieces if r['case']==a0[0]['case'] and int(r['part'])==k)for k in range(1,8)]
  assert sum(table_count)==[0,151,286,354][g]
  assert all(r['sha256']==r['join20']==r['join7'] and r['six']==r['join9']for r in a0)
  checks.append(dict(group=g,model=gt(g),tables=sum(table_count),six_tables=sum(table_count[:6]),Q_tables=table_count[6],points=len(a0),frames=sum(int(r['frames'])for r in a0),**{k:sum(int(q[k])for q in a0)for k in ['regular','applied','changed','hits','feedback','MA1_matches','R0_matches']},row_errors=0,state_errors=0,full_failures=0))
  for c in cfgs:
   cost=[x for x in pieces if x['cfg']==c]
   full=pair(g,c,'ALL','Current','parent');six=pair(g,c,'SIX','Current','six')
   addq=pair(g,c,'ALL','SIX','add_Q');qonly=pair(g,c,'Q','Current','only_Q')
   assert abs(addq-float(mainrows[str(g),'full','NM',c]['bd_611_pct']))<1e-7
   assert abs(qonly-float(mainrows[str(g),'Q','Current',c]['bd_611_pct']))<1e-7
   total=0;sumQ=0
   for k,n in enumerate([*mask,'SIX','ALL'],1):
    if k<=6:
     solo=pair(g,c,n,'Current','single');total+=solo
     last=pair(g,c,'ALL','no'+n,'last_on_full')
     drop=pair(g,c,'no'+n,'ALL','drop_from_full')
     add6=pair(g,c,'SIX','less'+n,'last_on_six')
     drop6=pair(g,c,'less'+n,'SIX','drop_from_six')
    elif n=='Q':
     solo=qonly;last=addq;drop=pair(g,c,'SIX','ALL','drop_Q');add6=drop6=''
    else:
     solo=six if n=='SIX'else full;last=drop=add6=drop6=''
    er=moth(g)+rate_id[n] if n in rate_id else''
    if er:assert abs(solo-float(prev[er,][c]))<1e-7,(g,c,n,solo,prev[er,][c])
    tm=timing[er,c]['ratio']if er else''
    s=[r for r in cost if n=='ALL'or n=='SIX'and int(r['part'])<7 or int(r['part'])==k]
    cnt=sum(int(r['events'])for r in s);applied=sum(int(r['applied'])for r in s);hits=sum(int(r['hits'])for r in s)
    nt=table_count[k-1] if k<=7 else sum(table_count[:6])if n=='SIX'else sum(table_count)
    matrix.append(dict(group=g,model=gt(g),cfg=c,id=mark(g,n),target=n,meaning=task[n],families=digits(mask[n]if k<=7 else B if n=='SIX'else F),tables=nt,bd=solo,add_full=last,drop_full=drop,add_six=add6,drop_six=drop6,events=cnt,applied=applied,hits=hits,reads_any=hits/sum(int(v['events'])for v in cost),reads_target=hits/cnt if cnt else'',peak=max(int(v['peak'])for v in s),dec_pct=tm,timing_ref=er,rounds=timing[er,c]['rounds']if er else''))
    if n=='Q':sumQ=total+solo
   summary.append(dict(group=g,model=gt(g),cfg=c,parent=full,sum_six=total,six=six,Q=qonly,add_Q=addq,sum_seven=sumQ,reassembled=pair(g,c,'JOIN7','Current','combined_all'),delta=pair(g,c,'JOIN7','ALL','check_7'),check20=pair(g,c,'JOIN20','ALL','check_20'),check9=pair(g,c,'JOIN9','SIX','check_9'),decode=timing[moth(g)+'all',c]['ratio'],six_dec=timing[moth(g)+'six',c]['ratio']))
 write(tables/'main.csv',summary);write(tables/'check.csv',checks);write(tables/'matrix.csv',matrix);write(tables/'direct.csv',outcomes);write(tables/'curves.csv',curves)
 assert len(outcomes)==len(db(outcomes,'group','cfg','trial','reference'))
 print(len(matrix),len(outcomes),len(curves))
if __name__=='__main__':aggregate()

