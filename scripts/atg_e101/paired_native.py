from fresh101 import *
def main():
    plans=define()
    tags=['E1','E2']
    # Four disjoint encoder lanes, never share logical core 4 used for decoder timing.
    lanes=[1,3,8,10]
    schedules=[]
    for i,core in enumerate(lanes):
        ranked=[]
        for j,qp in enumerate([22,27,32,37]):
            d=(i+j)%4
            key=places[d//2][0];tag=tags[d%2]
            x=next(t for t in plans if t['title']==key and t['qp']==qp)
            ranked.append((tag,dict(x,cpu_id=core)))
        schedules.append(ranked)
    for tag in tags:
        conf=dict(tag=tag,validation='native only; not fed into fitting',apps=json.loads((R/'versions'/tag/'identity.json').read_text()),scope=sha(folder/'scope.json'),lanes={x['case']:x['cpu_id']for b in schedules for t,x in b if t==tag})
        f=folder/('freeze_'+tag+'.json')
        if f.exists():assert json.loads(f.read_text())==conf
        write(f,json.dumps(conf,indent=1));sync()
    def lane(plan):
        for z in plan:run(z)
    with futures.ThreadPoolExecutor(4)as pool:list(pool.map(lane,schedules))
    for tag in tags:
        a=[];scores=[]
        for name,pos in places:
            z={}
            for model in ['Current',tag]:
                for q in (22,27,32,37):
                    v=json.loads((folder/model/f'LB_{name}_s{pos}_f3_q{q}'/'verified.json').read_text())
                    a.append(v);z[name,model,q]=v
            scores.append(curve(z,name,'Current',tag))
        dump(folder/(tag+'_points.csv'),a);dump(folder/(tag+'_curves.csv'),scores)
        print(tag,len(a),'points checked');sync()
if __name__=='__main__':main()
