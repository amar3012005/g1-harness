"""The harness with one robot at a time (instead of five):  G1_PYTHON=tools/one ./g1 ...   Same rooms, same referee, only slower and kinder to the computer."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from g1harness import bench, cli
_run = bench.run
def run(lib, step, versions, files, workers=1, shake=0, inside=False): return _run(lib, step, versions, files, workers=1, shake=shake, inside=inside)
bench.run = run
if __name__ == "__main__":      # a robot runs in its own process, which reads this file again
  try: cli.main(sys.argv[1:])
  except (KeyError, ValueError, PermissionError, RuntimeError, FileNotFoundError) as x: sys.exit("not done: %s" % (x.args[0] if x.args else x))
