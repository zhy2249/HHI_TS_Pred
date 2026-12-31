from means import *
def run():
 if not(meta/'split.txt').exists():shutil.copyfile(e4/'scripts/atg_e4/freeze/split.txt',meta/'split.txt')
 from_old=[]
 for ln in (meta/'split.txt').read_text().splitlines():
  nm,cl,n=ln.split()
  if cl=='2':continue
  seq,start,qp=re.fullmatch(r'(.+)_s(\d+)_q(\d+)',nm).groups()
  from_old.append((seq,int(start),int(start)+int(n),cl))
 assert sum(i[3]=='0'for i in from_old)==13
 data=get('individual');g=co.defaultdict(list);out=[];labels=[]
 for q in data:
  a=int(q['start']);b=a+int(q['frames']);name=q['seq']
  fit=any(seq==name and phase=='0'for seq,x,y,phase in from_old)
  same=any(seq==name and phase=='0'and x<b and y>a for seq,x,y,phase in from_old)
  screen=any(seq==name and phase=='1'for seq,x,y,phase in from_old)
  shared=any(seq==name and phase=='1'and x<b and y>a for seq,x,y,phase in from_old)
  labels.append(dict(case=q['case'],fit_source=int(fit),fit_overlap=int(same),screen_source=int(screen),screen_overlap=int(shared)))
  for key,ok in [('all_positions',True),('no_fit_overlap',not same),('no_fit_content',not fit),('other_content',not fit and not screen),('no_fit_or_screen_overlap',not shared and not same),('fit_overlap',same)]:
   if ok:g[key,q['cfg']].append(q)
 for (w,c),rr in g.items():
  z=by(rr,lambda r:r['seq']);h=dict(scope=w,cfg=c,seqs=len(z),points=len(rr),contents=' '.join(sorted(z)))
  h.update({k:mean(mean(float(x[k])for x in y)for y in z.values()) for k in ['gain508','gain567','without_sig','adv_lo','adv_hi']if k!='without_sig'})
  h['other']=mean(mean(float(x['gain567'])-float(x['567_sig'])for x in y)for y in z.values())
  h['wins']=sum(float(x['gain567'])>0 for x in rr)
  print(w,c,len(rr),len(z),h['wins'],*[round(h[k],5)for k in ['gain567','other','adv_lo','adv_hi']])
  out.append(h)
 save('overlap',labels);save('separation',out)
if __name__=='__main__':run()
