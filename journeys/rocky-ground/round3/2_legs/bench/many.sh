P=/Users/amar/Downloads/Heliostics/virtual-matrix-sandbox/.venv/bin/python
$P -W ignore -B bench/sim.py before/legs.py 144 -v > bench/n0.txt 2>&1
$P -W ignore -B bench/sim.py bench/legs_b.py 144 -v > bench/n1.txt 2>&1
$P -W ignore -B bench/sim.py bench/legs_c.py 144 -v > bench/n2.txt 2>&1
$P -W ignore -B bench/sim.py bench/legs_c.py 144 -v 'FOOT_D=[0,.07,.12,.20]' 'FOOT_C=[40,30,10,0]' > bench/n3.txt 2>&1
