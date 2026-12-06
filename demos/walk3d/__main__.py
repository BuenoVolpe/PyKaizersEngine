import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
#============================================================#
from demos.framework import run
#============================================================#
run(Path(__file__).parent)
