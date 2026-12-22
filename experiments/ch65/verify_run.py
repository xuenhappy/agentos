"""Check tensors and measurements, excluding non-repeatable elapsed times."""
import argparse
import json
from pathlib import Path
import numpy as np
import torch

def compare(original, new):
    for pattern in ("*.json","*.npz","*.pt"):
        files=sorted(original.glob(pattern))
        if not files:
            raise FileNotFoundError(f"Missing reference files {original / pattern}")
        for x in files:
            y=new/x.name
            if pattern=="*.json":
                if json.loads(x.read_text())!=json.loads(y.read_text()):
                    raise ValueError(f"Measurement mismatch in {y}")
            elif pattern=="*.npz":
                with np.load(x) as a, np.load(y) as b:
                    if set(a.files)!=set(b.files):
                        raise ValueError(f"Missing array in {y}")
                    for k in a.files:
                        np.testing.assert_array_equal(a[k],b[k],err_msg=f"{y} / {k}")
            else:
                torch.testing.assert_close(torch.load(x,weights_only=True),torch.load(y,weights_only=True),rtol=0,atol=0)
        print(original.name, pattern, len(files), "matched")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("seeds",nargs="+",type=int)
    opt=p.parse_args()
    for s in opt.seeds:
        base=Path("runs")/str(s)
        compare(base,opt.out/base)
