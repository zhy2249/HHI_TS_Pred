from timing11 import *
if __name__=='__main__':
    for _ in range(2400):
        if (R/'transferB/decoded.csv').is_file()and(R/'native/T1_direct.csv').is_file():break
        time.sleep(3)
    assert (R/'transferB/decoded.csv').is_file()and(R/'native/T1_direct.csv').is_file()
    # Per point two complementary orders on the same CPU. No extra frame output.
    run('main',2,['Current','W1','M4','B2','B5','T1','T1_0'])

