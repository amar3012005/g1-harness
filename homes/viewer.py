"""The live window on every robot in homes/:  python -m homes.viewer [port].  See homes/view/server.py"""
import sys
from homes.view.server import main
if __name__ == "__main__": main(int(sys.argv[1]) if len(sys.argv) > 1 else 8795)
