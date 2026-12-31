set -eu
for x in full1smooth full1base full1dist full3smooth full3base full3dist;do
  for step in {1..120};do if test -s "$x.fit" && grep -q '^RA_PartyScene_s320' "$x.log";then break;fi;sleep 2;done
  python3 rescore.py "$x"
done
