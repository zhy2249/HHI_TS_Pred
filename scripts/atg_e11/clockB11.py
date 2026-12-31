from timing11 import *
def main():
    for _ in range(4000):
        if all((R/k).is_file()for k in ['fromzip/T1_off.json','J128/decoded.csv','off/proof.json','F5/decoded.csv','native/rapid.csv','transferBJ/decoded.csv','segments/test.csv']):break
        time.sleep(3)
    else:raise TimeoutError('validation incomplete')
    if not(R/'timing/pilot/totals.csv').is_file():
        run('pilot',2,['Current','B4','F4','B5','F5','P1','J8','P2','J64'],True)
    run('next',2,['Current','B2','F4','F5','J64','J128'])
if __name__=='__main__':main()

