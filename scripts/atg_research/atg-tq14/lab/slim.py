from dataset import *
for i in range(6):
 header=np.load(data/f'audit{i}.npz')['meta']
 np.savez_compressed(data/f'size{i}.npz',meta=header[:,:4].astype('i4'))
