from equal101 import *
if __name__=='__main__':
    for i in range(900):
        if (R/'wider/summary.csv').exists():break
        time.sleep(2)
    assert (R/'wider/summary.csv').exists()
    main(['D1','E1','E2'],'confirm',2)
