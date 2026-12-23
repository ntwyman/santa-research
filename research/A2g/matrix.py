"""The additional trials are defined independently of their residuals."""
from cert import *
import time


def matrix(name):
    if name=='grid':
        for W in (90,95,100,105,110):
            for L in (0,1,3,10):
                if (W,L)==(100,3):continue
                for kind in KINDS:
                    yield kind,SEED,1000,W,L
    elif name.startswith('rep'):
        for n in (1000,10000):
            for seed in (SEED+1,SEED+2):
                for kind in KINDS:
                    if name in ('rep','rep'+kind):
                        yield kind,seed,n,100,3
    else:
        raise ValueError(name)


def work(name):
    t=time.monotonic()
    for args in matrix(name):
        par=(*args,384,4096,3000)
        spec=label(*par)
        if time.monotonic()-t>185: return
        run(*par)
        left=int(205-(time.monotonic()-t))
        if left<10:return
        batch(spec,left)
    print('checked',name,flush=True)


if __name__=='__main__':
    work(sys.argv[1])
