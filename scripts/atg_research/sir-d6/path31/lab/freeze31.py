from screen31 import *
def setup(save=True):
 short=[7,22,0]
 records=tab31('plan');cmds=(work31/'plan.txt').read_text().splitlines()
 chosen=[dict(records[r],id=str(i),original=str(r))for i,r in enumerate(short)]
 recipe=''.join(str(i)+' '+cmds[r].split(' ',1)[1]+'\n'for i,r in enumerate(short))
 if save:save31('small',chosen);put(work31/'small.txt',recipe)
 else:assert tab31('small')==chosen and (work31/'small.txt').read_text()==recipe
 ids=[0,2,3,29,35];cfg=(work31/'few.txt').read_text().splitlines()
 plan('valid',[list(map(int,cfg[i].split()[1:6]+cfg[i].split()[7:]))for i in ids],save)
 design=dict(reference='Current',purpose='Fixed-design retrospective check of simple zero-initialized causal models without pretrained correction weights. BVI-DVC 35 archived flows from 6 historical sources. Primary is two features, compare 9, 72 and 144 registers, 2/4/6 updates, prior frames reset. No CTC selection.',small=short,valid=ids,files={v.name:sha(v)for v in [lab31/'single31.hpp',lab31/'state31.hpp',lab31/'single31.cpp',lab31/'screen31.cpp',work31/'valid.txt',work31/'small.txt',tb31/'valid.csv',tb31/'small.csv']})
 f=pub31/'pilot.json';s=json.dumps(design,indent=2)+'\n'
 if f.exists():assert s==f.read_text()
 else:assert save;put(f,s)
if __name__=='__main__':setup()
