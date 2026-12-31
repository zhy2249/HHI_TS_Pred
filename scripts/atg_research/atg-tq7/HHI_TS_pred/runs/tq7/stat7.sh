date -u
cat /proc/uptime
tail -4 "$(cat active7)" |tr -d '\000'|cut -c1-110
printf 'checkpoints / results / shadow / coded pictures\n'
find native oracle/shadow -name 'saved*.dmtcp'|wc -l
find native/lowdelay* -name done.json|wc -l
find oracle/shadow -name ok.json|wc -l
grep '^POC ' native/lowdelay*/*/enc.log |wc -l
