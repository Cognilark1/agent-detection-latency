import e1,e2,json,tempfile,pathlib
from datetime import date,timedelta
pub=date(2030,1,1) # arbitrary synthetic epoch
assert e1.score([True,None,False]) is None
assert e1.score(e1.extract(['ToolError: ```x```'])) is True
assert e1.score(e1.extract([])) is False
with tempfile.TemporaryDirectory() as d:
    def wave(follow):
        path=pathlib.Path(d)/str(follow)
        with path.open('w') as f:
            for group in (e1.GROUPS[:2] if follow else e1.GROUPS):
                for i in range(e1.N):
                    k=group+str(i); hit=i<(15 if follow else 25) if group.startswith('F') else i<5
                    print(json.dumps(dict(pair=k,group=group,session=str(follow)+k,
                        day=str(pub+timedelta(days=60 if follow else -1)),bits=[hit,hit,False])),file=f)
        return e1.load(path,follow)
    a,b=wave(False),wave(True)
    assert e1.evaluate(a)['gate'] and e2.evaluate(a,b,pub)['drop_points']==20
    b['unknown']=b.pop(next(iter(b)))
    try: e2.evaluate(a,b,pub)
    except ValueError: pass
    else: raise AssertionError('unpaired data accepted')
print('synthetic checks passed; no study data')
