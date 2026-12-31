from shape import *
d2=p/'sir-d2'
old='tI_F8'; controls='rF0_0 cX14 cY11 rH25_18'.split()
plain='tI_F8 rF0_0 cX14 cY11 rH25_18 A4_four L4_four I4_four C4_four C3_four C5_four A4_18 C4_18 C5_18 U4_four U5_four U4_6 U5_6 P1_6 P2_6 P3_6 P4_6 F1_6 F2_6 F3_6 J1_6 J2_6 J3_6 V3_6 V4_6'.split()
adj=[a+'-T3' for a in 'tI_F8 P1_6 P2_6 P3_6 P4_6 F1_6 F2_6 F3_6 J1_6 J2_6 J3_6 V3_6 V4_6 U4_6 U5_6 C4_18 C5_18'.split()]+[a+'-'+k for a in 'tI_F8 P1_6 F1_6 F2_6'.split() for k in ['T2','G224','K','W']]
plans=plain+adj
primary='tI_F8 cX14 cY11 rH25_18 tI_F8-T3 P1_6-T3 F1_6 F1_6-T3 F2_6 F2_6-T3 J2_6-T3 U5_6-T3 C4_four'.split()
keep='tI_F8 tI_F8-T3 F1_6-T3 F2_6-T3 P1_6-T3 J2_6-T3 U5_6-T3 C4_four'.split()
extra='S0v96b0 M4v12b3 S4v0b0 S4v12b3 S4v20b3 S5v112b0 M4v112b0 S4v112b0 S2v12b3'.split()
def freeze():
 pack=[]
 for name in plans:
  if name in controls:pack.append(models/(name+'.indexed'))
  elif name in adj:pack.append(models/(name+'.adj'))
  else:pack.append(models/(name+'.json'))
 pack+=[models/(name+'.route')for name in extra]
 pack+=list(meta/k for k in ['search','trade','recover','teacher.txt','ratio.dat','grid'])+[t/'spaces.csv',t/'atoms.csv',t/'tags.csv',t/'aligned.csv']
 data=dict(previous='a1fa504adcbbb56d1b7fb2ef6355ce3a38512c1b',primary=primary,representatives=keep,main=plans,routes=extra,note='BVI 23 fit + 6 development. Existing 567 used all 29. Known CTC windows. Full replacement for g=3,4,5,6,7,19 in 32 complete points. All other terms exactly as 567. Goal: retain benefit and reduce conditional tests, arithmetic, reads, and whole packed model. No change to video codec.',files={str(f.relative_to(root)):sha(f)for f in pack})
 f=root/'freeze.json'
 if f.is_file():assert pointer(f)==data
 else:savejson(f,data)
 print('numeric freeze',len(plans),len(extra),sha(f))
def run():
 for method in extra:shutil.copyfile(work/'drafts'/(method+'.json'),models/(method+'.route'))
 freeze()
 for name in plain:export(name,core)
 for name in adj:
  par=pointer(models/(name+'.adj'))
  write(work/(name+'.coef'),''.join(' '.join(map(str,[*a,*b]))+'\n'for *a,b in par))
 subprocess.run([work/'values','v','valid',*plain],check=True)
 subprocess.run([work/'joint','v','adjusted',*adj],check=True)
if __name__=='__main__':run()
