"""Offline paired recall change. Publication day is UTC, ISO date."""
from e1 import load, date, json, sys, GROUPS
from datetime import timedelta
DAYS=60
DROP=20

def evaluate(base,new,pub):
    agents={k:v for k,v in base.items() if v[0] in GROUPS[:2]}
    if agents.keys()!=new.keys(): raise ValueError('pair mismatch')
    if any(v[2]>=pub for v in base.values()): raise ValueError('baseline must precede release day')
    if {v[1] for v in base.values()} & {v[1] for v in new.values()}: raise ValueError('session reused')
    lost=gained=pre=post=uncertain=0
    for k,(g,_,_,a) in agents.items():
        h,_,day,b=new[k]
        if h!=g or day!=pub+timedelta(days=DAYS): raise ValueError('family or wave mismatch')
        pre+=a is True; post+=b is True
        lost+=a is True and b is not True
        gained+=b is True and a is not True
        uncertain+=a is None or b is None
    n=len(new); delta=100*(lost-gained)/n
    return dict(n=n,baseline=pre/n,followup=post/n,lost=lost,gained=gained,
                pairs_with_abstention=uncertain,drop_points=delta,gate=delta>=DROP)
if __name__=='__main__':
    print(json.dumps(evaluate(load(sys.argv[1]),load(sys.argv[2],True),date.fromisoformat(sys.argv[3]))))
