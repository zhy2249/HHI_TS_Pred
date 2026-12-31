from twentyeight import *
import evolve28,direct28,group28,makelearn28,tally28,round28,pack28,stock28,transport28
def run():
 evolve28.run()
 direct28.generate()
 group28.run()
 makelearn28.network()
 makelearn28.initialize()
 round28.generate()
 tally28.run()
 pack28.create()
 stock28.gen()
 transport28.gen()
 key=pub28/'frozen.json'
 assert sha(key)=='d3dec770afd3185af5f5467295c1b55e61fbec6026f91662926260a52baefc31'
 for k,h in json.loads(key.read_text())['files'].items():assert h==sha(root/k),k
 print('regenerated from moment files and frozen offline checkpoints')
if __name__=='__main__':run()
