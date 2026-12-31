from metrics import *
paths=['joint','self','cross','wide']
def frozen():
 products=[models/(name+str(k)+'.readers')for name in ['joint','self','cross'] for k in [0,1,2,3,9]]
 products+=[models/('wide'+str(k)+'.readers')for k in [0,1,2,3]]
 products.extend([models/(k+'.kernel')for k in ['tau','plus']]+[models/'wide.readers',meta/'panel.txt',meta/'role.txt',t/'checked.csv',lab/'field.hpp',lab/'wide.hpp',lab/'extensions.hpp',lab/'final.cpp'])
 spec=dict(scope='567 all 37 roles, one fixed four-source model tested on five other names; development score excludes own name in all fitting',ref='02b5139d1237ef73050c3f8a8008d51190b5477c',main='B8',high='H16',light='L4',learning='Leave out each of the four build titles only for development scoring. Use fold 9 for all 5 audit titles. Score on observed bins. Everything except the final predicted probability is frozen.',data={str(s.relative_to(root)):sha(s)for s in products})
 f=root/'preaudit.json'
 if f.is_file():assert pointer(f)==spec
 else:write(f,json.dumps(spec,indent=2)+'\n')
 os.sync();print('Frozen',sha(f),flush=True)
if __name__=='__main__':frozen()

