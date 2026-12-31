from ctc16 import *
import observe16
def one(x):
 src,truth=original(x);cid=x['cid']
 v=observe16.process(dict(x,i=cid),src,truth,d5/'work'/(x['case']+'.rich'),wk/'ctckeys'/cid.zfill(3))
 assert v['old']==x['extra']
 return v
def run():
 assert sha(dist/'frozen.json')=='753aec25b1a10f01218df98bd2333d74a40d8cf4a025577966c0400bca0ef5f1'
 assert sha(previous/'tables/panel.csv')==json.loads((previous/'release/matrix.json').read_text())['panel']
 assert len(points)==44
 z=[u for u in take('bvi_charges')if u['label']in frozen];assert len(z)==4
 assert all(float(v['vs'+v['label'].replace('Sum','Arc')])>=-.06 for v in z)
 data=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for v in pool.map(one,points):data.append(v);print(len(data),v['i'],v['frames'],v['missing'],flush=True)
 export('keys_ctc',data)
if __name__=='__main__':run()
