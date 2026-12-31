set -eu
while [ ! -s closed.csv ]; do
  sleep 3
done
bash task7.sh python3 results7.py full
bash task7.sh python3 tally7.py full
bash task7.sh python3 bench7.py decode encode
