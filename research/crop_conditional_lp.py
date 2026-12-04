"""Independent Crop conditional analysis; terrestrial records, not cultivation outcomes."""
import csv, math, time
from pathlib import Path
from collections import Counter
from scipy.optimize import linprog
from itertools import product
ROOT=Path(__file__).resolve().parents[1]
FIELDS=['N','P','K','temperature','humidity','ph','rainfall']
def load():
    with (ROOT/'data/Crop_recommendation.csv').open() as f:
        return list(csv.DictReader(f))
def analyze(crop, windows, method='highs'):
    if method not in ('highs','highs-ds','highs-ipm'): raise ValueError('Invalid solver')
    rows=load()
    if crop not in {r['label'] for r in rows}: raise ValueError('Unknown crop')
    if not windows or set(windows)-set(FIELDS): raise ValueError('Invalid windows')
    for lo,hi in windows.values():
        if not (math.isfinite(lo) and math.isfinite(hi) and lo<=hi): raise ValueError('Invalid interval')
    keys=list(windows)
    counts=Counter((int(r['label']==crop),)+tuple(int(windows[k][0]<=float(r[k])<=windows[k][1]) for k in keys) for r in rows)
    worlds=list(product((0,1),repeat=len(keys)+1))
    n=len(rows)
    b=[int(all(w[1:])) for w in worlds]
    a=[w[0]*v for w,v in zip(worlds,b)]
    base=sum(counts[w]*v for w,v in zip(worlds,b))
    both=sum(counts[w]*v for w,v in zip(worlds,a))
    # Charnes-Cooper transformation: y=x/P(B), t=1/P(B).
    # Constrain empirical marginals and pairwise joints with tolerance 0.001.
    A=[];rhs=[]
    from itertools import combinations
    for size in (1,2):
        for idx in combinations(range(len(keys)+1),size):
            for vals in product((0,1),repeat=size):
                mask=[int(all(w[j]==v for j,v in zip(idx,vals))) for w in worlds]
                p=sum(counts[w]*v for w,v in zip(worlds,mask))/n
                A.extend([mask+[-min(1,p+.001)],[-v for v in mask]+[max(0,p-.001)]])
                rhs.extend([0,0])
    if not base: return {'n':n,'base':0,'both':0,'conditional':None,'bounds':None}
    eq=[[1]*len(worlds)+[-1],b+[0]]
    bounds=[]
    diagnostics=[]
    for sign in (1,-1):
        started=time.perf_counter()
        fit=linprog([sign*v for v in a]+[0],A_ub=A,b_ub=rhs,A_eq=eq,b_eq=[0,1],bounds=(0,None),method=method)
        bounds.append(float(sign*fit.fun) if fit.success else None)
        diagnostics.append({'seconds':time.perf_counter()-started,'status':int(fit.status),'message':str(fit.message),'iterations':int(fit.nit) if fit.nit is not None else None})
    return {'n':n,'base':base,'both':both,'conditional':both/base,'support':both/n,'lift':(both/base)/(sum(r['label']==crop for r in rows)/n),'bounds':bounds,'diagnostics':diagnostics,'worlds':len(worlds),'inequalities':len(A),'method':method,'note':'Partial marginal/pairwise LP bounds, not confidence intervals or extraterrestrial success. Apriori support/confidence constraints not yet integrated.'}
if __name__=='__main__':
    import json
    print(json.dumps(analyze('rice',{'ph':[7.2,8.2]}),indent=2))
