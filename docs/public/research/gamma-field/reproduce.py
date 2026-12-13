"""Recompute data and Figures 1-5 from bundled output. Never starts transport."""
from pathlib import Path
import subprocess,sys,os
ROOT=Path(__file__).resolve().parent
os.environ['MPLCONFIGDIR']=str(ROOT/'generated/matplotlib')
for script in ['analyze.py','figure1.py','figure2.py','figure3.py','figure4.py','figure5.py']:
    print('Running',script,flush=True)
    subprocess.run([sys.executable,str(ROOT/'scripts'/script)],cwd=ROOT,check=True)
print('Complete. See generated/data, generated/figures and generated/numerical_verification.json')
