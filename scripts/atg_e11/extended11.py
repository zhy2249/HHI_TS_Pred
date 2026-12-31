from records11 import *
import smoke11
def init():
    for phase in ['Phys','Budget']:
        xs=[];arms=set()
        for path in ('dev','ce','extra'):
            for x in rows(R/phase/path/'points.csv'):
                xs.append(project(x,status='integer_replay'if x['name']!='Current'else'reference'))
                if x['name']!='Current':arms.add(x['name'])
        matrix(M/'extra',xs,[('Current',name)for name in sorted(arms)],phase+'_')
    for p in ['strata.csv','indications.csv','controlled.csv','exposure.csv','limit.json','fit.json']:
        pick(R/'physics'/p,M/'extra'/p)
    for p in ['moments.csv','slopes.csv']:pick(R/'Phys'/p,M/'extra'/p)
    native()
def program():
    add=['H2','V2','V3','V4']
    for name in add:
        for target in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:checkapp(name,target)
    subprocess.run([sys.executable,'-B',T/'zip11.py',*add],check=True)
    prev=json.loads((R/'source-packages.json').read_text());old=R/'fromzip'
    portable=test/'portable.csv';proof=[x for x in rows(portable)if x['tag']not in add]
    for tag in add:
        for name in ['source','HHI']:
            f=R/'delivery'/('E11-'+tag+'-'+name+'.zip')
            prev[f.name]=sha(f)
        place=old/tag;mark=old/(tag+'.json')
        if not mark.is_file():
            (place/'bin').mkdir(exist_ok=True,parents=True)
            for x,y in [('bin/release',R/'versions'/tag),('cfg',R/'versions'/tag/'HHI/cfg')]:
                if not(place/x).exists():(place/x).symlink_to(y,target_is_directory=True)
            q=smoke11.test(place,tag,{})
            if tag!='H2':assert q['samples']==proof[0]['samples']
            write(mark,json.dumps(q));sync()
        proof.append(json.loads(mark.read_text()))
    dump(portable,proof);write(R/'source-packages.json',json.dumps(prev,indent=1));sync()
def usage():
    for script,opts in [('foot11',tags),('abi11',tags+['D1','H2'])]:
        subprocess.run([sys.executable,'-Bu',T/(script+'.py'),*opts],check=True)
    for name in ['costs','abi','sizes']:pick(R/'resource'/(name+'.csv'),cost/(name+'.csv'))
    for t in tags:
        for k in ['shape.csv','version.json']:
            if (R/t/k).exists():pick(R/t/k,cost/t/k)
        src=R/'resource'/(t+'_groups.csv')
        if src.exists():pick(src,cost/t/'groups.csv')
def queue():
    while not (R/'V4/decoded.csv').is_file():time.sleep(4)
    init()
    usage()
    program()
    while not(R/'native/V_direct.csv').is_file():time.sleep(4)
    external()
    write(R/'extended.json',json.dumps({'native':sha(test/'encodes.csv'),'programs':sha(R/'source-packages.json')}));sync()
if __name__=='__main__':queue()
