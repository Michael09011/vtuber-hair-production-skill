"""Non-destructive color adjustment, preserving alpha exactly; requires Pillow/numpy."""
from pathlib import Path
import argparse
import numpy as np
from PIL import Image

def tint_rgba(rgba: np.ndarray, base=.77, compress=.17, tint=(.11,-.04,.22)):
    if rgba.ndim != 3 or rgba.shape[-1] != 4 or rgba.dtype != np.uint8:
        raise ValueError("Expected RGBA uint8")
    if not (0 <= compress <= base <= 1):
        raise ValueError("Require 0 <= compress <= base <= 1")
    rgb=rgba[:,:,:3]/255.
    lum=rgb@np.array([.2126,.7152,.0722])
    strength=np.clip((lum-.12)/.64,0,1)
    f=base-compress*strength
    new=np.clip(rgb*f[:,:,None]+lum[:,:,None]*np.array(tint),0,1)
    out=rgba.copy()
    out[:,:,:3]=np.round(new*255).astype(np.uint8)
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--base',type=float,default=.77);p.add_argument('--compress',type=float,default=.17)
    p.add_argument('--tint',type=float,nargs=3,default=(.11,-.04,.22))
    a=p.parse_args()
    if a.source.resolve()==a.output.resolve() or a.output.exists():
        p.error("Output must be a new file")
    if a.output.suffix.lower()!='.png': p.error("Use lossless PNG to preserve alpha")
    x=np.array(Image.open(a.source).convert('RGBA'))
    y=tint_rgba(x,a.base,a.compress,a.tint)
    Image.fromarray(y).save(a.output)
    assert np.array_equal(np.array(Image.open(a.output))[:,:,3],x[:,:,3])
if __name__=='__main__': main()
