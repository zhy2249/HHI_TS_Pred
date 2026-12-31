from fresh103 import *
if __name__=='__main__':
    assert len(rows(R/'D1/decoded.csv'))==48
    write(folder/'D1_supplement.json',json.dumps(dict(selection=sha(R/'Selective/ce/means.csv'),version=sha(R/'D1/version.json'),scope=sha(folder/'scope.json'),note='C1 & D1 use the same independent positions, sealed before consulting their native results. No fitting on these cases.'),indent=1));sync()
    os.environ['E103_LANE']='1';start('D1')
