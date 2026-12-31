from twentysix import *
import origin26,palette26,pack26,emit26,core26
def run():
 origin26.code();palette26.work()
 pack26.pack();core26.gen();emit26.generate()
 key=pub26/'frozen.json'
 assert sha(key)=='7b289fb8a35ed9e7b38117ce3bdf29a9932f5bc8a4527b45d9c5287af016ab95'
 for k,h in json.loads(key.read_text())['files'].items():assert h==sha(root/k),k
 print('recreated network inputs from the original projections and normal equations, frozen manifests match')
if __name__=='__main__':run()
