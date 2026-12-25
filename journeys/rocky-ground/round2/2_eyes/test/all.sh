#!/bin/zsh
# all.sh FOLDER SEEDS OUT : every case side by side
cd ${0:h}
for c in 0 1 2 3 4 5 6 7; do OMP_NUM_THREADS=1 /Users/amar/Downloads/Heliostics/virtual-matrix-sandbox/.venv/bin/python rough.py $1 $c $2 > $3_$c.txt 2>&1 & done; wait; cat $3_?.txt
