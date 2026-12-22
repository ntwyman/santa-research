"""Independent exhaustive reservation search with no equality or dominance pruning."""
import random
from calibrate import trial
import sys

relax='--relax' in sys.argv
cap=0 if relax else 2


def brute(s,leaders,a,allowance):
    best=0
    def visit(i,rooms,credit,waste,base,delta):
        nonlocal best
        if i<a:
            best=min(best,delta)
            return
        base+=i in leaders
        def step(slots,c,w):
            d=delta+(len(slots)-base)*(i+4 if i==a else 1)
            if d<=allowance: visit(i-1,slots,c,w,base,d)
        if s[i]==2 and credit:
            step(rooms,credit-1,waste)
            return
        options=[(s[i],credit,waste)]
        if s[i]==2:
            options=[(10,4,waste)]
            if i<1173 or waste<cap:
                options.append((5,1,waste+1))
        for x,c,w in options:
            for j,r in enumerate(rooms):
                if r>=x:
                    step(rooms[:j]+[r-x]+rooms[j+1:],c,w)
            step(rooms+[100-x],c,w)
    visit(len(s)-1,[],0,0,0,0)
    return -best

rng=random.Random(41770)
for _ in range(250):
    a=rng.choice([1168,1170,1173,1250])
    s=[0]*a+rng.choices([2]*7+[5,10,20,35,40,45],k=rng.randint(6,10))
    leaders=set()
    slack=0
    for i in range(len(s)-1,a-1,-1):
        if s[i]>slack or rng.random()<0.2:
            leaders.add(i)
            slack=100
        slack-=s[i]
    b=rng.randint(0,8)
    actual,_=trial(s,leaders,a,len(s),b)
    if relax:
        # Unlimited spending in the independent search. The relaxation
        # may report no terminal state when the old plan violates the cap.
        assert max(actual,0)>=brute(s,leaders,a,100000)
    else:
        assert actual==brute(s,leaders,a,b)
print('250 offset and crossing exhaustive checks passed')
