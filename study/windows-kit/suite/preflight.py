from pathlib import Path
import json, numpy as np, PIL, PIL.Image, sys, subprocess
assert np.linalg.norm(np.eye(1))==1
PIL.Image.new('RGB',(1,1))
subprocess.run(['node.exe','-e',"require('koffi').load('./screen.dll')"],check=True)
data={'numpy':np.__version__,'pillow':PIL.__version__}
Path('checks/libraries.json').write_text(json.dumps(data,indent=2))
print('Numerical, image and SDL dependencies loaded.')
