# Embedded CPython uses an isolated import path. Add only our temporary work folder.
import sys,runpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(1,str(Path(__file__).resolve().parent/"wheels"))
del sys.argv[0]
runpy.run_path(sys.argv[0],run_name='__main__')
