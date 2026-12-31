from five import *
def gen():
 f=srcdir/'replay5.cpp';s=f.read_text()
 s=s[:s.index(' a4x::Walker')]+''' node5::Node<false,2> pred;
 vector<node5::Position>pos;
 int now=0;
 Machine(const string&path,const string&node):pos(node5::readnode(node)){
  pred.strength=3;pred.load(path+"/path5/work");
 }
 void reset(unsigned b){
  pred.reset();
  now=lower_bound(pos.begin(),pos.end(),b,[](auto&a,unsigned u){return a.at<u;})-pos.begin();
  assert(now<int(pos.size())&&pos[now].at==b);
 }
 void enter(unsigned i,int id){
  if(now<int(pos.size())&&pos[now].at==i){
   if(id!=65535){
    pred.begin(pos[now]);
    if(id==0xd671||id==0xd673)pred.z=_mm256_setzero_si256();
    if(id==0xd672||id==0xd673)pred.projected=_mm256_setzero_si256();
   }
   now++;
  }
 }
 int next(int method,const Event&e,const Side&s){return method==65535?e.role==37?512:e.u:pred.query(e,s);}
 void update(int method,int y){if(method!=65535)pred.commit(y);}
'''+s[s.index('};\nint main'):]
 s=s.replace('65535,567,0xd684,0xd685,0xd645','65535,0xd685,0xd671,0xd672,0xd673')
 put(srcdir/'factor5.cpp',s);compile5('factor5')
 t=(srcdir/'charge5.py').read_text().replace("wk/'bvi'","wk/'factor'").replace('replay5','factor5')
 t=t[:t.index('codes={')]+'''codes={65535:'Current',0xd685:'Both',0xd671:'Readout',0xd672:'Structure',0xd673:'Neither'}
ids={'Both':'3_0','Readout':'3_1','Structure':'3_2','Neither':'3_3'}
'''+t[t.index('source='):]
 t=t[:t.index('reference=')]+'''reference={(x['i'],x['mode']):x['digest']for x in take('branch_check_points')if x['width']=='8'}
known={(x['i'],x['label']):x for x in take('bvi_bits')}
'''+t[t.index('def step'):]
 t=t.replace("reference[(i,)+ids[label]]","reference[i,ids[label]]").replace("if label in ('Current','567','P128'):assert known[i,label]['digest']==digest","if label in ('Current','Both'):assert known[i,'C8'if label=='Both'else 'Current']['digest']==digest")
 t=t[:t.index('  v.update(total')]+'''  v.update(gain=100*(int(known[i,'P128']['bits'])-v['bits'])/den,over_zero=100*(out[4]['bits']-v['bits'])/den,ideal=100*(float(known[i,'P128']['nominal'])-v['nominal'])/den)
'''+t[t.index(" with stem.with_suffix('.csv')"):]
 t=t[:t.index(" export('bvi_bits'")]+""" export('ab_bits',arr)
 exp=[]
 for i,rows in by(arr,lambda r:r['i']).items():
  d={x['label']:x for x in rows};m=co[i]
  ans=dict(i=i,cfg=m['cfg'],seq=m['seq'],qp=m['qp'])
  ans.update({k:d[k]['gain']for k in ids})
  ans['joint']=ans['Both']-ans['Readout']-ans['Structure']+ans['Neither']
  ans['read_extra']=ans['Both']-ans['Structure'];ans['struct_extra']=ans['Both']-ans['Readout']
  exp.append(ans)
 export('ab_points',exp)
 z=report(exp,[*ids,'joint','read_extra','struct_extra'],[])
 for r in z:
  seq=[u for u in exp if u['cfg']==r['cfg']]
  r['pos']=sum(q['joint']>0 for q in seq)
  print(r)
 export('ab_roll',z)
if __name__=='__main__':main()
"""
 put(srcdir/'charge_ab.py',t)
if __name__=='__main__':gen()
