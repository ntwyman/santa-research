from cert import *
from exact import solve
from collections import Counter

def test():
    for W in (90,95,100,105,110):
        for L in (0,1,3,10):
            checks=Counter()
            for j in range(24):
                n=9+j%4
                s=draw(KINDS[j%3],SEED+j,n)
                exact,optimal=solve(s,W,L)
                groups,_=beam(s,W,L,128,512,3000)
                b=score(s,groups,W,L)
                assert b>=exact
                checks['beam_exact']+=b==exact
                for old in (groups,optimal,[[i] for i in range(n)]):
                    for A in (0,36):
                        val=single(s,old,W,L,A)
                        assert val<=exact
                        checks['trials']+=1
                        checks['loose']+=val<exact
            record(OUT/'tiny.csv',dict(W=W,L=L,cases=24,trials=checks['trials'],
                                       beam_exact=checks['beam_exact'],loose=checks['loose']))

if __name__=='__main__':test()
