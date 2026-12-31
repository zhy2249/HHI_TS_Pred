from equal101 import *
if __name__=='__main__':
    for i in range(800):
        if (R/'matched/summary.csv').exists():break
        time.sleep(2)
    assert (R/'matched/summary.csv').exists()
    main(['F1','F2','G1'],'wider',2)
