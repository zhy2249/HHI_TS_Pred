from twentyseven import *
import actor27,trust27,joint27,pair27,pack27,core27,emit27
def run():
 actor27.train(False)
 trust27.run()
 joint27.build()
 pair27.join()
 pack27.create()
 core27.gen()
 emit27.generate()
 key=pub27/'frozen.json'
 assert sha(key)=='bd8d9d1d033bbcee84f075600fd06d210f9346682a120ba788fdf1b2acb09efe'
 for k,h in json.loads(key.read_text())['files'].items():assert h==sha(root/k),k
 print('regenerated frozen paired updates from the normal equations, gradient and control labels')
if __name__=='__main__':run()
