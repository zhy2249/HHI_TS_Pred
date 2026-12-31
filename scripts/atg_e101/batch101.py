from native101 import *
def batch(tag,group,model):
    log=R/('build'+tag+'.log')
    with log.open('wb')as dest:subprocess.run(['make','-j'],cwd=W,env=clean(),stdout=dest,stderr=dest,check=True)
    inventory(tag)
    folder=R/tag;folder.mkdir(exist_ok=True)
    write(folder/'order.txt',model+' 0\n')
    if not (folder/'streams').exists():(folder/'streams').symlink_to(R/group/'streams',target_is_directory=True)
    validate(tag,True);validate(tag,False,3);sync()
if __name__=='__main__':batch(*sys.argv[1:])
