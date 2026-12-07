"""All identifiers and training scenarios are fabricated."""
from datetime import date, timedelta


def scenario():
    modules = ['Data Literacy', 'Workplace Safety', 'Project Planning', 'Process Quality']
    employees = [{'id': f'E{i:03}', 'name': f'Demo Employee {i:03}',
                  'department': f'Department {i%3+1}', 'team': f'Team {i//3%2+1}',
                  'category': 'Technical' if i%2 else 'Operations'} for i in range(1, 49)]
    sessions = []
    for i in range(12):
        start = date(2027, 1, 4) + timedelta(days=8*i)
        sessions.append({'id': f'S{i+1:03}', 'module': modules[i%4],
                         'start': start.isoformat(), 'end': (start+timedelta(days=1)).isoformat(), 'capacity': 10})
    eligibility = [(e['id'], m) for i,e in enumerate(employees) for j,m in enumerate(modules)
                   if (i+j)%5 != 0 and not (m=='Project Planning' and e['category']=='Operations')]
    completed = [(e['id'], 'Workplace Safety') for e in employees[::7]]
    return employees, sessions, eligibility, completed
