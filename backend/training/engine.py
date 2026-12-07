"""Pure deterministic training allocation, independent of ORM and UI."""
from collections import Counter, defaultdict, deque
from datetime import date
import unicodedata


def normalize(value):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD', str(value))
                            if not unicodedata.combining(c)).casefold().split())


def allocate(employees, sessions, eligibility, completed=(), existing=(), spacing_days=15):
    """Greedy capacity allocation; fairness rotates departments, then teams.

    Explicit eligibility pairs are required. Existing and completed modules
    prevent repeat enrollment. Spacing is measured between session start dates.
    This is a heuristic, not a global optimizer.
    """
    if type(spacing_days) is not int or spacing_days < 0:
        raise ValueError('spacing_days must be a nonnegative integer')
    people = {e['id']: e for e in employees}
    slots = {s['id']: s for s in sessions}
    if len(people) != len(employees) or len(slots) != len(sessions):
        raise ValueError('duplicate employee or session ID')
    dates = {}
    for sid, s in slots.items():
        a, b = date.fromisoformat(s['start']), date.fromisoformat(s['end'])
        if b < a or type(s['capacity']) is not int or s['capacity'] < 0 or not normalize(s['module']):
            raise ValueError('invalid session dates, module or capacity')
        dates[sid] = (a, b)
    allowed = {(p, normalize(m)) for p, m in eligibility}
    seen = defaultdict(set)
    for p, m in completed:
        if p not in people: raise ValueError('unknown employee in completion')
        seen[p].add(normalize(m))
    if any(p not in people or not m for p, m in allowed):
        raise ValueError('invalid eligibility record')
    booked = defaultdict(list)
    counts = Counter()
    existing = list(existing)
    if len(set(existing)) != len(existing): raise ValueError('duplicate existing enrollment')
    for p, sid in existing:
        if p not in people or sid not in slots: raise ValueError('unknown existing enrollment')
        booked[p].append(sid)
        seen[p].add(normalize(slots[sid]['module']))
        counts[sid] += 1
        if counts[sid] > slots[sid]['capacity']: raise ValueError('existing capacity exceeded')
    result, reasons = [], Counter()
    department_cursor = 0
    team_cursor = defaultdict(int)
    for sid in sorted(slots, key=lambda k: (dates[k][0], str(k))):
        s = slots[sid]; module = normalize(s['module']); start, end = dates[sid]
        groups = defaultdict(lambda: defaultdict(list))
        for p, e in sorted(people.items(), key=lambda kv: (len(booked[kv[0]]), str(kv[0]))):
            if counts[sid] >= s['capacity']: break
            if (p, module) not in allowed: reasons['not_eligible'] += 1; continue
            if module in seen[p]: reasons['module_already_taken'] += 1; continue
            if any(start <= dates[x][1] and dates[x][0] <= end for x in booked[p]):
                reasons['overlap'] += 1; continue
            if any(abs((start - dates[x][0]).days) < spacing_days for x in booked[p]):
                reasons['spacing'] += 1; continue
            groups[e['department']][e['team']].append(p)
        departments = sorted(groups)
        queues = {d: {t: deque(ps) for t, ps in groups[d].items()} for d in departments}
        while departments and counts[sid] < s['capacity']:
            d = departments[department_cursor % len(departments)]
            teams = sorted(queues[d]); t = teams[team_cursor[d] % len(teams)]
            p = queues[d][t].popleft()
            result.append((p, sid)); counts[sid] += 1; booked[p].append(sid); seen[p].add(module)
            team_cursor[d] += 1; department_cursor += 1
            if not queues[d][t]: del queues[d][t]
            if not queues[d]: departments.remove(d)
    return {'allocations': result, 'rejections': dict(reasons),
            'capacity': sum(s['capacity'] for s in sessions),
            'occupied': sum(counts.values())}
