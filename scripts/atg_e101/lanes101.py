from fresh101 import *
def both():
    plans=define()
    for tag in ('C1','D1'):
        proof=folder/('freeze_'+tag+'.json')
        z=dict(tag=tag,selection='C/E development, held-out positions only used for verification',apps=json.loads((R/'versions'/tag/'identity.json').read_text()),scope=sha(folder/'scope.json'))
        if proof.exists():assert z==json.loads(proof.read_text())
        write(proof,json.dumps(z,indent=1));sync()
    def lane(core):
        for tag in ('C1','D1'):
            for x in plans:
                if x['cpu_id']!=core:continue
                run((tag,x))
    with futures.ThreadPoolExecutor(4) as p:list(p.map(lane,[0,2,6,8]))
    for tag in ('C1','D1'):start(tag)
if __name__=='__main__':both()
