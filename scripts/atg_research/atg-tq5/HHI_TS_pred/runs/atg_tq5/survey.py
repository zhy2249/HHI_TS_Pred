from sift import *
def sel(x):
 v=x['j'];u=x['L'];l=x['lev'];idx=x['r'];st=x['st']&1;oc=x['O'];m=x['M'];occupied=x['nz'];g=x['gj3'];s=x['sj3'];d=g-x['graw']
 return dict(init=(v==u)*1,sg=np.clip(s//64,-1,7)+1,gt=g//64,occ=oc,lev=np.minimum(l,5),s0=st,count=np.minimum(occupied,8),pos=np.minimum(v,5),pcorr=(np.clip(d//16,-5,5)+5),ctx=x['ctx'],area=np.log2(x['h']*x['w']).astype(int),mode=np.minimum(x['type'],8),poc=x['poc'])
def show(keys,final):
 x=joint(keys,final);m=sel(x)
 arr=x['delta'];w=x['weight']
 for name in ['init','gt','sg','occ','lev','s0','count','pos','pcorr','area','mode','poc']:
    labels=m[name]
    print(name,'L')
    v=labels.max()+1
    for i in range(4):
        z=(x['case']==i)
        g=np.bincount(labels[z],w[z]*arr[z],minlength=v);h=np.bincount(labels[z],w[z],minlength=v)
        print(i,' '.join(str(round(100*a/b))if b>150 else'_'for a,b in zip(g,h)))
if __name__=='__main__':show(dev,True);show(dev,False)
