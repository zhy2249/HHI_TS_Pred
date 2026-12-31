from analysis_ma import *
def export(live):
 direct=ix(read('results'),'cfg','candidate','ref')
 model=ix(read('work'),'cfg','run')
 clocks=ix(read('clock_summary'),'cfg','method')if live else{}
 obj={'LB':{},'RA':{}}
 for cfg in obj:
  for g in (1,2,3):
   for x in plan(g):
    v=label(g,x);t=direct[cfg,v,'Current'];a=direct.get((cfg,v,label(g,0)),dict(bd_611_pct=0,BQMall=0,Johnny=0))
    u=model[cfg,v];clk=clocks.get((cfg,v),dict(rounds='—',ratio_pct=None,vs_A8_pct=None))
    view='A'if x<8 else'O'if x<30 else'D'if x<50 else'B'
    i=x-10 if view=='O'else x-30
    title=titles[i] if view in 'OD'else description(g,x)
    if x==fullmap[g]:title='全量重训'
    z=direct.get((cfg,v,label(g,fullmap[g])),{})
    parent=label(g,fullmap[g])
    rate=0 if v==parent else float(z['bd_611_pct'])if z else None
    ok=not int(model[cfg,label(g,i+10)]['eligible_tables'])if view in 'OD'else False
    obj[cfg][v]=dict(name=v,group=g,id=x,order=x if x else 8,view=view,title=title,sps=hex(identifier(g,x)),bd=float(t['bd_611_pct']),loss=float(a['bd_611_pct']),nohead=float(t['noheader']),c=float(t['BQMall']),e=float(t['Johnny']),lc=float(a['BQMall']),le=float(a['Johnny']),tables=u['eligible_tables'],total=u['physical_tables'],bytes=u['table_B'],cells=u['free_cells'],wins=int(t['wins']),cover=float(u['coverage_pct']),tests=float(u['checks_per_bin']),read=float(u['reads_per_bin']),cpu=float(clk['ratio_pct'])if live else None,vscpu=float(clk['vs_A8_pct'])if live else None,rounds=clk['rounds'],parent=parent,refit=rate,empty=ok)
 assert len(obj['LB'])==len(obj['RA'])==177
 target=root/'MA1.html'if live else lab/'preview.html'
 put(target,replace((lab/'dashboard.html').read_text(),'@@DATA@@',json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)))
 print('web table',target.name,target.stat().st_size)
if __name__=='__main__':export('--draft'not in sys.argv)
