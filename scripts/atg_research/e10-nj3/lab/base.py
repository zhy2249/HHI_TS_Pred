from core import *
import numpy as np,math,zlib
Y=p/'e10-r1-splitflag';X=p/'e10-r1-split';E=p/'e10-r0123';S=p/'e10-st2';M0=p/'e10-ma1'
origin=X/'HHI';lib=origin/'source/Lib';inl=(lib/'CommonLib/E10Models.inl').read_text()
release=root/'release';W0=rd(E/'metadata/bvi.json')
def get(k):return rows(tables/(k+'.csv'))
def oldtab(k):return rows(Y/'tables'/(k+'.csv'))
def fd(k):return rows(X/'tables'/(k+'.csv'))
def idx(rows0,*keys):
 a={tuple(r[k] for k in keys):r for r in rows0};assert len(a)==len(rows0);return a
tests={r['case']:r for r in oldtab('cases')}
cfgs=('LB','RA');sets=('main','hold','extra');roles=['SplitFlag','SplitQtFlag','SplitHvFlag','Split12Flag']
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
