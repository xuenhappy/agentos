"""Run from a fresh directory. Output is written to ./results/."""
from pathlib import Path
import subprocess,sys,os
root=Path(__file__).resolve().parent
out=Path.cwd()/'results'
out.mkdir(exist_ok=True)
for file in ('toy.py','dynamics.py','verify.py'):
    for extra in ([[]] if file=='verify.py' else [['13'],['37'],['71']]):
        subprocess.run([sys.executable,str(root/file),*extra],cwd=out,check=True)
files=[*root.glob('*.csv'),root/'summary.json']
print("Bytewise identical files:",sum((out/p.name).read_bytes()==p.read_bytes() for p in files),'/',len(files))
