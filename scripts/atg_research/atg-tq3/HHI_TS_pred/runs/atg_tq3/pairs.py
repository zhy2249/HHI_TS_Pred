from collections import defaultdict
def load(n):
 return [tuple(map(int,x.split()))for x in open('diff/'+n+'.txt') if len(x.split())==14]
dec=load('dec')
enc=load('enc')
t=defaultdict(set)
for x in enc:t[x[:6]].add(x)
print(len(dec),len(enc),len(t))
count=0
for i,x in enumerate(dec):
 if x not in t[x[:6]] and t[x[:6]]:
    if count<12:
        print(i,'D',*x)
        y=min(t[x[:6]],key=lambda s:sum(p!=q for p,q in zip(s,x)))
        print('E',[(j,a,b)for j,(a,b)in enumerate(zip(x,y)) if a!=b])
    count+=1
print('vary',count)
