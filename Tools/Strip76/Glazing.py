"""Create a tiling smoked-glass layer with vertical drapes and fine surface streaking."""
from pathlib import Path
import sys
import numpy as np
cache=Path(__file__).resolve().parents[2]/"MyProject/Saved/Strip76"
sys.path.insert(0,str(cache/"lib"))
from PIL import Image
rand=np.random.default_rng(1976)
n=1024
x,y=np.meshgrid(np.arange(n)/n,np.arange(n)/n)
def tile(s):
    return np.sin(np.pi*2*s)
fold=tile(31*x+.18*tile(4*x)+.12*tile(6*x)+.03*tile(y))
streak=rand.normal(size=(1,n))*2+rand.normal(size=x.shape)*1.6
def save(name,data):
    Image.fromarray(np.clip(data,0,255).astype(np.uint8)).convert("RGB").save(cache/("T_Glass_"+name+".png"))
save("D",133+fold*17+11*tile(5*x)+streak+5*tile(57*y))
save("R",65+streak*2+7*tile(x*4)*tile(y))
save("N",np.stack([127.5+tile(3*x)*.85,127.5+tile(2*y)*.7,255+0*x],axis=2))
