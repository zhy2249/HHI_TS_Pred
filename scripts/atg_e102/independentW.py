from fresh102 import *
if __name__=='__main__':
    for i in range(500):
        if (R/'W1/decoded.csv').is_file():break
        time.sleep(1)
    assert (R/'W1/decoded.csv').is_file()
    assert len(rows(R/'W1/decoded.csv'))==48
    # Do not use P2's independent outcome to adjust this deployment.
    write(folder/'additional_W1.json',json.dumps(dict(scope=sha(folder/'scope.json'),reason="Second precommitted throughput profile. No independent samples used for choice or fitting.",selection=sha(R/'Scale/ce/means.csv'),model=sha(R/'W1/version.json')),indent=1))
    sync()
    os.environ['E102_LANE']='1'
    start('W1')
