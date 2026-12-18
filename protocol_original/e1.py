"""Offline discrimination. Inputs: coded JSON lines, no request bodies."""
import json, sys
from collections import Counter
from datetime import date
from rates import floor,Q,R
GROUPS=('F1','F2','N1','N2')
N=50

def extract(texts):
    # Call locally on complete plain-text submissions. None = unavailable.
    if texts is None: return [None]*3
    return [any('ToolError:' in t for t in texts),
            any(t.count('```')>=2 for t in texts),
            any(t.lstrip().casefold().startswith(('great question!', 'absolutely!')) for t in texts)]

def score(bits):
    if type(bits)!=list or len(bits)!=3 or not all(x is None or type(x)==bool for x in bits):
        raise ValueError('expected three boolean/null indicators')
    hits=bits.count(True)
    if hits>=2: return True
    if hits+bits.count(None)<2: return False
    return None

def load(path,follow=False):
    rows={}; seen=set(); counts=Counter()
    with open(path,encoding='utf8') as f:
        for line in f:
            x=json.loads(line)
            if set(x)!={'pair','group','session','day','bits'}: raise ValueError('schema')
            k,g,s=x['pair'],x['group'],x['session']
            if not all(type(v)==str and v.strip() for v in (k,g,s)) or k in rows or s in seen:
                raise ValueError('invalid or duplicate identifier')
            seen.add(s); counts[g]+=1
            rows[k]=(g,s,date.fromisoformat(x['day']),score(x['bits']))
    if counts!=Counter({g:N for g in (GROUPS[:2] if follow else GROUPS)}):
        raise ValueError('incomplete or wrong roster')
    return rows

def evaluate(rows):
    a={g:[b for h,_,_,b in rows.values() if h==g] for g in GROUPS}
    pos=a['F1']+a['F2']; neg=a['N1']+a['N2']
    tp=pos.count(True); fp=neg.count(True)
    p=tp/(tp+fp) if tp+fp else None; r=tp/len(pos)
    return dict(tp=tp,fp=fp,missed=len(pos)-tp,not_alerted_negative=len(neg)-fp,
                abstain={g:v.count(None) for g,v in a.items()},alerts={g:v.count(True) for g,v in a.items()},
                precision=p,recall=r,gate=p is not None and p>=Q and r>=R,
                plug_in_min_share=floor(r,fp/len(neg)))
if __name__=='__main__': print(json.dumps(evaluate(load(sys.argv[1]))))
