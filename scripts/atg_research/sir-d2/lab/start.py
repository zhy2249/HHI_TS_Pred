from base import *
def init(tag):
 a=pointer(models/('x'+tag+'.json'));b=a['book'];write(meta/(tag+'.book'),f"{lg(len(b[0]))} {len(b)}\n"+''.join(' '.join(map(str,v))+'\n'for v in b))
if __name__=='__main__':
 for tag in sys.argv[1:]:init(tag)
