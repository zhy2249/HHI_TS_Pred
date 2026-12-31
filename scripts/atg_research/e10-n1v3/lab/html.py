from query import *
def emit():
 ar={v:{}for v in variants}
 avail=ix(read('cost_available'),'cfg','method')
 p0=ix(read('points'),'case','method')
 diag=ix([r for r in read('qp')if r['reference']=='Current'],'cfg','candidate','title','qp')
 cpu=ix(read('clock_points'),'case','method') if live else {}
 for v in variants:
  for m in range(1,33):
   a=e(v,m);r=dict(f=m,m=num(v,m),name=name(m),size=int(bank[a]['fixed_B']),units=int(bank[a]['n']),maxt=int(bank[a]['max_units']),field=int(bank[a]['fields']))
   for c in cfgs:
    u=summ[c,a,'Current']
    d=dep[c,a];pts=[]
    for key,info in cat.items():
     if info['config']!=c:continue
     t=p0[key,a];qp=t['qp'];title=t['seq'];tim=cpu.get((key,a))
     pts.append([title,qp,float(t['anchor_kbps']),float(t['rate_kbps']),float(t['delta_pct']),float(diag[c,a,title,qp]['bd_611_pct']),float(tim['ratio'])if tim else None])
    edges=[]
    for j in bits:
     k=j if m==32 else ((m^j)or 32)
     x=summ[c,e(v,k),a]
     edges.append([float(x['bd_611_pct']),x['wins']])
    r[c]=dict(avail=float(avail[c,a]['coverage_pct']),saving=float(avail[c,a]['bits_per_hit']),bd=bd(c,a),r=clock(c,a),peak=clock(c,a,'peak'),y=float(u['bd_y_pct']),u=float(u['bd_u_pct']),z=float(u['bd_v_pct']),bq=float(u['BQMall']),jo=float(u['Johnny']),check=float(d['test_target']),read=float(d['read_target']),vsH=bd(c,e('L',m),e('H',m)),vsOld=bd(c,a,'old_'+name(m)),pts=pts,edges=edges)
   ar[v][m]=r
 dest=out/'N1.html'
 put(dest,(report/'page.tpl').read_text().replace('__DATA__',json.dumps(dict(models=ar),ensure_ascii=False,allow_nan=False,separators=(',',':'))))
 subprocess.run(['node',lab/'visit.cjs',dest],check=True)
if __name__=='__main__':emit()
