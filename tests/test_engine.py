import unittest
from collections import Counter
from datetime import date
from training.engine import allocate, normalize
from training.synthetic import scenario
from training.imports import validate_rows, parse_upload


def session(sid,module,start='2027-01-04',end='2027-01-05',capacity=10):
    return dict(id=sid,module=module,start=start,end=end,capacity=capacity)

class AllocationTests(unittest.TestCase):
    def setUp(self):
        self.people=[dict(id=f'E{i}',department=f'D{i%3}',team=f'T{i%2}') for i in range(9)]
        self.allowed=[(e['id'],m) for e in self.people for m in ['Safety','Quality']]
    def test_capacity(self):
        r=allocate(self.people,[session('S','Safety',capacity=4)],self.allowed)
        self.assertEqual(len(r['allocations']),4)
    def test_explicit_eligibility(self):
        r=allocate(self.people,[session('S','Safety')],[('E1','Safety')]); self.assertEqual(r['allocations'],[('E1','S')])
    def test_normalization_and_history(self):
        r=allocate(self.people,[session('S',' SáFETY ')],self.allowed,[('E1','safety')]); self.assertNotIn(('E1','S'),r['allocations'])
        self.assertEqual(normalize('  Équipe   A '),'equipe a')
    def test_no_repeat_module(self):
        r=allocate(self.people,[session('A','Safety'),session('B',' safety ','2027-02-04','2027-02-05')],self.allowed)
        self.assertEqual(len(r['allocations']),len(self.people))
    def test_overlap(self):
        r=allocate(self.people,[session('A','Safety'),session('B','Quality','2027-01-05','2027-01-06')],self.allowed,spacing_days=0)
        self.assertEqual(len(r['allocations']),len(self.people)); self.assertEqual(r['rejections']['overlap'],len(self.people))
    def test_spacing_boundary(self):
        for offset,start,expected in [(14,'2027-01-18',9),(15,'2027-01-19',18)]:
            with self.subTest(offset=offset):
                r=allocate(self.people,[session('A','Safety'),session('B','Quality',start,start)],self.allowed)
                self.assertEqual(len(r['allocations']),expected)
    def test_fairness_initial_round(self):
        r=allocate(self.people,[session('A','Safety',capacity=3)],self.allowed)
        self.assertEqual(len({next(e['department'] for e in self.people if e['id']==p) for p,s in r['allocations']}),3)
    def test_existing_capacity(self):
        r=allocate(self.people,[session('A','Safety',capacity=1)],self.allowed,existing=[('E0','A')]); self.assertEqual(r['allocations'],[]);self.assertEqual(r['occupied'],1)
    def test_invalid_capacity(self):
        with self.assertRaises(ValueError): allocate(self.people,[session('A','Safety',capacity=-1)],self.allowed)
    def test_bad_dates(self):
        with self.assertRaises(ValueError): allocate(self.people,[session('A','Safety','2027-01-06','2027-01-05')],self.allowed)
    def test_duplicates(self):
        with self.assertRaises(ValueError): allocate(self.people+[self.people[0]],[session('A','Safety')],self.allowed)
    def test_invalid_existing(self):
        with self.assertRaises(ValueError): allocate(self.people,[session('A','Safety')],self.allowed,existing=[('E0','unknown')])
    def test_demo_reconciliation(self):
        employees,sessions,allowed,completed=scenario(); r=allocate(employees,sessions,allowed,completed)
        self.assertEqual(r,allocate(employees,sessions,allowed,completed))
        self.assertEqual(r['occupied'],len(r['allocations'])); self.assertLessEqual(r['occupied'],r['capacity'])
        slot={s['id']:s for s in sessions}; count=Counter(s for p,s in r['allocations']); history=set((p,normalize(m)) for p,m in completed); per={}
        for p,sid in r['allocations']:
            s=slot[sid]; key=(p,normalize(s['module'])); self.assertNotIn(key,history); history.add(key); self.assertIn((p,s['module']),allowed)
            for previous in per.get(p,[]):
                self.assertGreaterEqual(abs((date.fromisoformat(s['start'])-date.fromisoformat(previous['start'])).days),15)
                self.assertTrue(s['start']>previous['end'] or previous['start']>s['end'])
            per.setdefault(p,[]).append(s)
        for sid,n in count.items(): self.assertLessEqual(n,slot[sid]['capacity'])
        self.assertEqual(allocate(employees,sessions,allowed,completed,r['allocations'])['allocations'],[])

class ImportTests(unittest.TestCase):
    def row(self): return dict(id=' demo-1 ',name=' Demo Person ',department='D1',team='T1',category='Technical')
    def test_trim_and_normalize_id(self):
        rows,err=validate_rows([self.row()]);self.assertEqual(rows[0]['id'],'DEMO-1');self.assertEqual(rows[0]['name'],'Demo Person');self.assertFalse(err)
    def test_duplicate(self):
        rows,err=validate_rows([self.row(),self.row()]);self.assertEqual(len(rows),1);self.assertEqual(len(err),1)
    def test_missing(self):
        rows,err=validate_rows([{}]);self.assertFalse(rows);self.assertTrue(err)
    def test_csv(self):
        rows,err=parse_upload('sample.csv',b'id,name,department,team,category\nE1,Demo,D,T,C\n');self.assertEqual(len(rows),1);self.assertFalse(err)
    def test_headers(self):
        with self.assertRaises(ValueError): parse_upload('bad.csv',b'id,name\nE1,Demo\n')
    def test_oversized(self):
        with self.assertRaises(ValueError): parse_upload('large.csv',b'x'*2_000_001)
    def test_xlsx(self):
        from openpyxl import Workbook
        import io
        wb=Workbook();ws=wb.active;ws.append(['id','name','department','team','category']);ws.append(['E1','Demo','D','T','C']);f=io.BytesIO();wb.save(f);wb.close()
        rows,err=parse_upload('sample.xlsx',f.getvalue());self.assertEqual(len(rows),1);self.assertFalse(err)
