from thirty import *
def transform(tag):
 s=(lab29/(tag+'29.py')).read_text()
 for a,b in [('twentynine','thirty'),('work29','work30'),('tb29','tb30'),('pub29','pub30'),('lab29','lab30'),('tab29','tab30'),('save29','save30'),('ctc29','ctc30'),('bvi29','bvi30'),('matrix29','matrix30'),('seal29','seal30'),('frozen29','frozen30'),('replay29','replay30'),('SIR-D6-29','SIR-D6-30'),('D6-29','D6-30')]:
  s=s.replace(a,b)
 return s
def generate():
 s=transform('ctc').replace('ctc28 as base','ctc29 as base').replace('tab28','tab29').replace('pub28','pub29').replace('matrix28','matrix29').replace('tb28','tb29')
 s=s.replace('len(index)==1496','len(index)==1628')
 put(lab30/'ctc30.py',s)
 put(lab30/'proof30.py',transform('proof'))
 put(lab30/'clock30.py',transform('clock').replace('Lite28','Lean29'))
 s=transform('time').replace('Lite28','Lean29').replace('vsLite','vsLean').replace('23156','23768').replace("int(z['full'])","int(z['fixed'])")
 put(lab30/'time30.py',s)
 s=transform('effect').replace("['Current','567','Joint27','Lite28','Lean29','Core29','Duo29']","['Current','567','Joint27','Lean29','Slim30','Byte30','Open30']").replace('Lite28','Lean29').replace('vsLite','vsLean').replace('report29','report30')
 put(lab30/'effect30.py',s)
 s=transform('rd').replace("'Duo29']","'Duo29','Slim30','Byte30','Open30']").replace('[34:', '[37:').replace('[2:34]', '[2:37]').replace('34)for y in ids[37:', '37)for y in ids[37:')
 put(lab30/'rd30.py',s)
 s=transform('reviewb').replace('from thirty import *','from thirty import *\ncode29={v["i"]:v for v in tab29("review") if v["label"]=="Lean29"}').replace("vsLite=delta('Lite28')","vsLite=delta('Lite28'),vsLean=100*(float(code29[i]['fileBits'])-float(q['fileBits']))/d").replace("'vsLite','vs27'","'vsLite','vsLean','vs27'").replace("x['vsLite']","x['vsLean']").replace("a['vsLite']","a['vsLean']")
 put(lab30/'reviewb30.py',s)
if __name__=='__main__':generate()
