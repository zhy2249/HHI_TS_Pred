from base import *
for folder in sorted((V/'no_mark').glob('*')):
 name=folder.name
 if (folder/'ok.json').exists():print(name,'complete')
 else:
    print(name,'frames',(folder/'encode.log').read_text().count('POC   '))
