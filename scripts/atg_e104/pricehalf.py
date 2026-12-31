from billcheck import *
def after():
    for _ in range(900):
        if len(list((out/'J1R2').glob('*/verified.json')))==8:break
        time.sleep(2)
    assert len(list((out/'J1R2').glob('*/verified.json')))==8
    verify('J1',2,'main')
    for _ in range(600):
        if (R/'timing/pilot/totals.csv').is_file():break
        time.sleep(2)
    assert (R/'timing/pilot/totals.csv').is_file()
    launch('J1',['3'],'main')
    verify('J1',3,'main')
if __name__=='__main__':after()
