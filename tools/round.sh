#!/bin/sh
# one whole round by the harness itself, one robot at a time, agents one after the other, their thinking on screen:  tools/round.sh "pick up" ROOMS
cd "$(dirname "$0")/.." || exit 1
G1_PYTHON="$PWD/tools/one"; export G1_PYTHON; PY=../virtual-matrix-sandbox/.venv/bin/python; rm -f runs/.round_done
echo "1. The stable skills run in $2 rooms, three times each"
B=$(ls -d runs/2* | tail -1); ./g1 improve "$1" --rooms "$2"; D=$(ls -d runs/2* | tail -1)
if [ "$D" = "$B" ]; then echo "no new round" | tee runs/.round_done; exit 1; fi
echo "$D" > runs/.round_now
echo "2. The owners look at the failures: $D"
if $PY tools/agents_live.py "$D"; then echo "3. The gate: new against old in the same rooms"; ./g1 go "$D" | tee "$D/gate.txt"; echo "finished $D" > runs/.round_done; else echo "agents stopped $D" > runs/.round_done; fi
cat runs/.round_done
