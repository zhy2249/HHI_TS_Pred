from freeze import *
def score():
 for tag in extra:
  lines=[]
  for code,(gate,rows)in pointer(models/(tag+'.route')).items():
   lines.append(' '.join([*code.split('_'),str(len(gate)),*map(str,gate)]))
   for b,idx,v,s in rows:lines.append(f'{b} {s} {len(idx)} '+' '.join(f'{i} {j}' for i,j in zip(idx,v)))
  write(work/(tag+'.tree'),'\n'.join(lines)+'\n')
 subprocess.run([work/'rcheck',*extra],check=True)
if __name__=='__main__':score()
