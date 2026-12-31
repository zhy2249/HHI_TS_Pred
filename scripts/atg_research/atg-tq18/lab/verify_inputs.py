from runner import *
import sys
def main():
 p=root/'reference/points.csv'
 if p.is_file():
  for r in read(p):
   s=source(r['cfg'],r['seq'])
   assert s['config']==r['cfg_sha'] and s['sc']==r['seq_sha'] and s['video']==r['raw'] and s['ts']==int(r['ts']) and s['start']==int(r['start']) and s['n']==int(r['n']),r
 for c in ['AI','LB','RA']:
  for t in titles:
   s=source(c,t); print(c,t,'start=',s['start'],'step=',s['ts'],'frames=',s['n'],s['video'])
 print('All input windows verified')
if __name__=='__main__':main()
