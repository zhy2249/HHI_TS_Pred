from base import *
def initplan():
 ids='N01.1 N01.2 N01.3 N01.4 N03.3 N03.1 N03.2 N06.1 N06.2 N06.3 N04.2 N04.1 N04.3 N05.1 N05.2 N05.4 N05.3 N02.1 N02.3 N02.2 N07.3 N07.4 N07.6 N07.5 N08.4 N08.3 N08.1 N08.6 N07.1 N09.4 N09.2 N09.5 N08.2 N09.3 N09.1 N08.5 N07.2'.split()
 titles={q['key']:q['what'] for q in loadfile(meta/'review.csv')};assert set(ids)==set(titles)and len(ids)==37
 save('targets',[dict(id=i,key=k,unit=k[:3],label=titles[k])for i,k in enumerate(ids)])
 write(meta/'role.txt',' '.join(str(int(k[1:3])-1)for k in ids)+'\n')
 name=['BQMall','Johnny','BasketballDrill','PartyScene','FourPeople','KristenAndSara','RaceHorsesC','BlowingBubbles','BQSquare']
 lr=[];a=idx(get('checked'),'case')
 for i,x in enumerate(get('cases')):
  k=x['case'];n=name.index(x['seq'])
  lr.append(dict(cid=i,title_id=n,split='build'if n<4 else 'audit',n=a[k,]['records'],**x))
 save('panel',lr)
 write(meta/'panel.txt',''.join(' '.join(map(str,[x['case'],x['cid'],x['title_id'],int(x['cfg']=='RA'),x['n'],x['ref_bits']]))+'\n'for x in lr))
 print([(k,len(z),sum(int(x['n'])for x in z))for k,z in by(lr,lambda x:(x['split'],x['cfg'])).items()])
if __name__=='__main__':initplan()

