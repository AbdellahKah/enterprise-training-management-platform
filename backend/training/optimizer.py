"""Maximum-cardinality allocation with fixed existing bookings (SciPy/HiGHS)."""
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from .engine import allocate, normalize


def optimize(employees, sessions, eligibility, completed=(), existing=(), spacing_days=15, time_limit=20):
    from scipy.optimize import milp, Bounds, LinearConstraint
    from scipy.sparse import coo_matrix
    import numpy as np
    eligibility, completed, existing = map(list, (eligibility, completed, existing))
    baseline = allocate(employees, sessions, eligibility, completed, existing, spacing_days)
    slots = {s['id']:s for s in sessions}
    dates = {sid:(date.fromisoformat(s['start']), date.fromisoformat(s['end'])) for sid,s in slots.items()}
    allowed = {(p,normalize(m)) for p,m in eligibility}
    taken = {(p,normalize(m)) for p,m in completed}
    booked = defaultdict(list)
    occupancy = Counter()
    for p,s in existing:
        booked[p].append(s); occupancy[s]+=1; taken.add((p,normalize(slots[s]['module'])))
    def clash(s,t):
        a,b=dates[s]; c,d=dates[t]
        return (a<=d and c<=b) or abs((a-c).days)<spacing_days
    pairs = [(p['id'],s) for p in sorted(employees,key=lambda r:r['id']) for s in sorted(slots)
             if (p['id'],normalize(slots[s]['module'])) in allowed and (p['id'],normalize(slots[s]['module'])) not in taken
             and occupancy[s]<slots[s]['capacity'] and not any(clash(s,t) for t in booked[p['id']])]
    if not pairs: return {**baseline,'method':'milp','optimal':True,'greedy_count':len(baseline['allocations'])}
    if len(pairs)>3000: return {**baseline,'method':'greedy-fallback','optimal':False,'greedy_count':len(baseline['allocations'])}
    by_session, by_module, by_person = defaultdict(list),defaultdict(list),defaultdict(list)
    for i,(p,s) in enumerate(pairs):
        by_session[s].append(i); by_module[p,normalize(slots[s]['module'])].append(i); by_person[p].append(i)
    rr,cc,limits=[],[],[]
    def constraint(indices, limit):
        rr.extend([len(limits)]*len(indices));cc.extend(indices);limits.append(limit)
    for s,ix in by_session.items(): constraint(ix,slots[s]['capacity']-occupancy[s])
    for ix in by_module.values(): constraint(ix,1)
    for ix in by_person.values():
        for i,j in combinations(ix,2):
            if clash(pairs[i][1],pairs[j][1]): constraint([i,j],1)
    if not limits: raise ValueError('no capacity constraints')
    A=coo_matrix((np.ones(len(rr)),(rr,cc)),shape=(len(limits),len(pairs))).tocsc()
    result=milp(-np.ones(len(pairs)),integrality=np.ones(len(pairs)),bounds=Bounds(0,1),constraints=LinearConstraint(A,-np.inf,np.array(limits)),options={'time_limit':time_limit,'mip_rel_gap':0.0})
    if result.x is None or np.max(np.abs(result.x-np.round(result.x)))>1e-5 or np.any(A@np.round(result.x)>np.array(limits)+1e-6):
        return {**baseline,'method':'greedy-fallback','optimal':False,'greedy_count':len(baseline['allocations'])}
    selected=[pair for pair,x in zip(pairs,result.x) if x>0.5]
    if len(selected)<len(baseline['allocations']): return {**baseline,'method':'greedy-fallback','optimal':False,'greedy_count':len(baseline['allocations'])}
    return {'allocations':selected,'capacity':baseline['capacity'],'occupied':len(existing)+len(selected),'rejections':{},'method':'milp','optimal':result.status==0,'greedy_count':len(baseline['allocations'])}
