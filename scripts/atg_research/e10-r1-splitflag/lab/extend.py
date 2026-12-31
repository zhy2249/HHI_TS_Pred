from host import *
import host
addon=root/'extended';plus=addon/'HHI'
def extended():
 sig=dict(**arm(150,'Signal',set(),role='signal'),sps='0xB796',origin='',screen=0,scope_name='SF',parent='C')
 ext=plans+[{k:str(s) for k,s in sig.items()}]+[dict(q,screen=0)for q in get('diag_plan')]+get('post_plan')
 assert len(ext)==214 and len(set(t['sps']for t in ext))==214
 return ext
def build():
 host.proj=plus;host.src=plus/'source';pl=extended()
 plus.mkdir(parents=True,exist_ok=True)
 host.generate(pl,17)
 from special import reduce_cost
 reduce_cost(plus,pl)
 assert rows(plus/'SF1-modes.csv')[:149]==plans
 write(tables/'all_modes.csv',pl)
 write(tables/'changes.csv',[dict(file=str(f.relative_to(plus)),original=sha(origin/f.relative_to(plus)),main=sha(proj/f.relative_to(plus)),extended=sha(f)) for f in sorted((plus/'source').rglob('*'))if f.is_file()and sha(origin/f.relative_to(plus))!=sha(f)])
 print('214 modes generated')
if __name__=='__main__':build()
