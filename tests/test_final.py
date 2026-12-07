import io
import unittest
from collections import Counter
from datetime import date
from training.synthetic import scenario
from training.optimizer import optimize
from training.engine import allocate, normalize
from training.reports import summaries, workbook, invitations

class OptimizerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.employees,cls.sessions,cls.allowed,cls.completed=scenario()
        cls.result=optimize(cls.employees,cls.sessions,cls.allowed,cls.completed)
    def test_global_capacity(self):
        self.assertTrue(self.result['optimal']);self.assertEqual(self.result['occupied'],110)
        self.assertGreaterEqual(self.result['occupied'],self.result['greedy_count'])
    def test_constraints(self):
        slots={s['id']:s for s in self.sessions}; allowed={(p,normalize(m)) for p,m in self.allowed};done={(p,normalize(m)) for p,m in self.completed};count=Counter();dates={}
        for p,s in self.result['allocations']:
            row=slots[s]; key=(p,normalize(row['module']));self.assertIn(key,allowed);self.assertNotIn(key,done);done.add(key);count[s]+=1;self.assertLessEqual(count[s],row['capacity']);start=date.fromisoformat(row['start']);end=date.fromisoformat(row['end'])
            for a,b in dates.get(p,[]): self.assertTrue(end<a or b<start);self.assertGreaterEqual(abs((start-a).days),15)
            dates.setdefault(p,[]).append((start,end))
    def test_rerun(self):
        result=optimize(self.employees,self.sessions,self.allowed,self.completed,self.result['allocations']);self.assertEqual(result['allocations'],[])
    def test_empty(self): self.assertEqual(optimize(self.employees,self.sessions,[])['occupied'],0)
    def test_improves_greedy(self):
        p=[{'id':'A','department':'D','team':'T'},{'id':'B','department':'D','team':'T'}];s=[{'id':'1','module':'X','start':'2027-01-01','end':'2027-01-01','capacity':1},{'id':'2','module':'Y','start':'2027-01-02','end':'2027-01-02','capacity':1}];e=[('A','X'),('A','Y'),('B','X')];self.assertEqual(allocate(p,s,e)['occupied'],1);self.assertEqual(optimize(p,s,e)['occupied'],2)

class ReportsTests(unittest.TestCase):
    def setUp(self):
        base={'employee_id':'E1','name':'=1+1','department':'D','session_id':'S1','module':'Demo','start':'2027-01-01','end':'2027-01-02'};self.rows=[dict(base,attendance='PRESENT',score=85),dict(base,employee_id='E2',attendance='ABSENT',score=None),dict(base,employee_id='E3',attendance='PENDING',score=None)]
    def test_denominators(self):
        r=summaries(self.rows)[0];self.assertEqual(r['attendance_rate'],.5);self.assertEqual(r['average_score'],85);self.assertEqual(r['enrollments'],3)
    def test_empty_metrics(self): self.assertEqual(summaries([]),[])
    def test_xlsx(self):
        from openpyxl import load_workbook
        w=load_workbook(io.BytesIO(workbook(self.rows)));self.assertEqual(w.sheetnames,['Enrollments','Department KPIs']);self.assertEqual(w['Enrollments'].max_row,4);self.assertNotEqual(w['Enrollments']['B2'].data_type,'f');w.close()
    def test_pdf(self):
        b=invitations(self.rows);self.assertTrue(b.startswith(b'%PDF-'));self.assertGreater(len(b),1000)
