#!/bin/bash
# all.sh path/to/eyes.py : ordinary, steepest and level invented ground
cd "$(dirname "$0")/.."; PY=/Users/amar/Downloads/Heliostics/virtual-matrix-sandbox/.venv/bin/python
for a in "0 10" "100 10 hard" "50 4 flat"; do echo "#### $a"; $PY test/ground_test.py $1 $a; done
