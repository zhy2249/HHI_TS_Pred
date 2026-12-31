from qbase import *
W0={}
tests=cases
def sourcepaths(k):
 if k in W0:
  f=W0[k];return Path(f['file']),f['md5'],None
 t=tests[k]
 if t['window']!='hold':
  m=in0[k];return Path(m['file']),m['md5'],S/'traces'/k/'events.dat'
 ev=p/'e10-n1v5/hold'/k/'events.dat'
 if not ev.is_file():ev=S/'traces'/k/'events.dat'
 folder=Path.home()/'.codex/worktrees'
 if t['cfg']=='RA':
  y=folder/'ts-r85/HHI_TS_pred/runs/ts_r85/points'/k/'reference'
  y=y/rd(y/'ok.json')['attempt'];f=y/'stream.bin'
 else:
  y=folder/('atg-e9-lab/HHI_TS_pred/runs/atg_e9_20261217/ce/data' if t['seq']=='BasketballDrill'else'atg-e85-model/HHI_TS_pred/runs/atg_e85_20261216/data')/k;f=y/'input.bin'
 lg=y/'encode.log'
 if not lg.is_file():lg=y/'encoder.log'
 assert sha(lg)==t['log'];return f,re.findall(r'\[MD5:([\w,]+)\]',lg.read_text()),ev
in0=rd(S/'metadata/inputs.json')
def banks(k):return (X if tests[k]['window']=='main' else Y)/'work'/k/'banks.dat'
def raw(k):return T/'raw'/k
def more(k):
 r=ltr[k];u=Path.home()/'.codex/worktrees'
 if r['cfg']=='RA':
  y=u/'ts-r85/HHI_TS_pred/runs/ts_r85/points'/k/'reference'
  y=y/rd(y/'ok.json')['attempt'];f=y/'stream.bin'
 else:
  y=u/('atg-e85-model/HHI_TS_pred/runs/atg_e85_20261216/data'if r['seq']=='RaceHorsesC'else'atg-e9-lab/HHI_TS_pred/runs/atg_e9_20261217/ce/data')/k;f=y/'input.bin'
 log0=y/'encode.log';assert sha(log0)==r['log']
 md=re.findall(r'\[MD5:([\w,]+)\]',log0.read_text())
 return f,md,raw(k)/'events.dat'
ltr={q['case']:q for q in rows(G/'tables/later_cases.csv')}
allcases={**tests,**ltr}
def origin0(k):return more(k) if k in ltr else sourcepaths(k)
def bankpath(k):return raw(k)/'banks.dat' if k in ltr else banks(k)

def file1(k):return (raw(k) if k in ltr else L/"work"/k)/"n1.dat"
