"""Run with Python 3 + NumPy. All indices in output files start at one."""
import numpy as np, os, csv, math, json
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sets=['ItalyPowerDemand','ArrowHead','BasicMotions']
def read(name,split):
    file=('' if name==sets[0] else name+'_')+split+'.ts'
    lines=Path(file).read_text(encoding='utf-8-sig').splitlines()
    rows=[s.strip().split(':') for s in lines[next(i for i,s in enumerate(lines) if s.strip().lower()=='@data')+1:] if s.strip()]
    a=np.array([[np.fromstring(c,sep=',') for c in r[:-1]] for r in rows])
    assert np.isfinite(a).all()
    return a,np.array([r[-1] for r in rows])
