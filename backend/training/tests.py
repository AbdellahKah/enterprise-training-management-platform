from django.core.management import call_command
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient
from .models import Enrollment, Employee

class APITests(TestCase):
    @classmethod
    def setUpTestData(cls): call_command('seed_demo')
    def setUp(self): self.api=APIClient()
    def test_overview(self):
        r=self.api.get('/api/overview/');self.assertEqual(r.status_code,200);self.assertEqual(r.json()['employees'],48);self.assertEqual(r.json()['capacity'],120)
    def test_preview_commit_and_repeat(self):
        a=self.api.post('/api/allocation/',{'commit':False},format='json');self.assertEqual(a.status_code,200);self.assertEqual(Enrollment.objects.count(),0);self.assertGreater(len(a.json()['allocations']),0)
        b=self.api.post('/api/allocation/',{'commit':True},format='json');self.assertEqual(b.status_code,200);self.assertEqual(a.json()['allocations'],b.json()['allocations']);self.assertEqual(Enrollment.objects.count(),len(b.json()['allocations']))
        c=self.api.post('/api/allocation/',{'commit':True},format='json');self.assertEqual(c.status_code,200);self.assertEqual(c.json()['allocations'],[])
    def test_invalid_commit(self): self.assertEqual(self.api.post('/api/allocation/',{'commit':'true'},format='json').status_code,400)
    def test_attendance(self):
        self.api.post('/api/allocation/',{'commit':True},format='json');pk=Enrollment.objects.first().pk;url=f'/api/enrollments/{pk}/'
        self.assertEqual(self.api.patch(url,{'attendance':'ABSENT','score':80},format='json').status_code,400)
        self.assertEqual(self.api.patch(url,{'attendance':'PRESENT','score':101},format='json').status_code,400)
        self.assertEqual(self.api.patch(url,{'attendance':'PRESENT','score':80},format='json').status_code,200);self.assertEqual(Enrollment.objects.get(pk=pk).score,80)
    def test_import_preview(self):
        f=SimpleUploadedFile('synthetic.csv',b'id,name,department,team,category\nNEW1,Demo,D,T,C\n');r=self.api.post('/api/employees/preview/',{'file':f},format='multipart');self.assertEqual(r.status_code,200);self.assertEqual(r.json()['valid_rows'],1);self.assertFalse(Employee.objects.filter(pk='NEW1').exists())

    def upload(self, endpoint, content):
        return self.api.post('/api/employees/'+endpoint+'/', {'file': SimpleUploadedFile('synthetic.csv', content)}, format='multipart')
    def test_employee_directory(self):
        r=self.api.get('/api/employees/'); self.assertEqual(r.status_code,200); self.assertEqual(len(r.json()),48)
    def test_import_commit_and_repeat(self):
        content=b'id,name,department,team,category\nNEW1,Demo,D,T,C\nNEW2,Demo Two,D,T,C\n'
        r=self.upload('commit',content); self.assertEqual(r.status_code,200); self.assertEqual(r.json()['inserted'],2)
        self.assertEqual(Employee.objects.count(),50)
        r=self.upload('commit',content); self.assertEqual(r.status_code,400); self.assertEqual(Employee.objects.count(),50)
        self.assertEqual(self.api.get('/api/overview/').json()['employees'],50)
    def test_import_atomic_invalid_row(self):
        r=self.upload('commit',b'id,name,department,team,category\nNEW1,Demo,D,T,C\nNEW2,,D,T,C\n')
        self.assertEqual(r.status_code,400); self.assertEqual(Employee.objects.count(),48)
    def test_import_existing_conflict(self):
        identifier=Employee.objects.first().pk.encode()
        r=self.upload('commit',b'id,name,department,team,category\n'+identifier+b',Duplicate,D,T,C\nNEW1,Demo,D,T,C\n')
        self.assertEqual(r.status_code,400); self.assertFalse(Employee.objects.filter(pk='NEW1').exists())
    def test_imported_employee_requires_eligibility(self):
        r=self.upload('commit',b'id,name,department,team,category\nNEW1,Demo,D,T,C\n'); self.assertEqual(r.status_code,200)
        r=self.api.post('/api/allocation/',{'commit':True},format='json'); self.assertEqual(r.status_code,200)
        self.assertFalse(Enrollment.objects.filter(employee_id='NEW1').exists()); self.assertEqual(Enrollment.objects.count(),110)

class ManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls): call_command('seed_demo')
    def setUp(self): self.api=APIClient()
    def test_planning(self):
        body={'id':'NEW','module':'New training','start':'2027-05-01','end':'2027-05-02','capacity':4}
        self.assertEqual(self.api.post('/api/planning/',body,format='json').status_code,201)
        self.assertEqual(self.api.post('/api/planning/',dict(body,capacity=0),format='json').status_code,400)
    def test_eligibility(self):
        body={'employee_id':'E001','module':'Data Literacy','enabled':True}
        self.assertEqual(self.api.post('/api/eligibility/',body,format='json').status_code,200)
        self.assertEqual(self.api.post('/api/eligibility/',dict(body,employee_id='bad'),format='json').status_code,400)
    def test_cancel_and_exports(self):
        self.assertEqual(self.api.post('/api/allocation/',{'commit':True},format='json').status_code,200)
        row=Enrollment.objects.first();self.assertEqual(self.api.get('/api/metrics/').status_code,200)
        self.assertTrue(self.api.get('/api/exports/excel/').content.startswith(b'PK'))
        self.assertTrue(self.api.get('/api/exports/invitations/',{'session':row.session_id}).content.startswith(b'%PDF'))
        self.assertEqual(self.api.delete(f'/api/enrollments/{row.pk}/cancel/').status_code,204)
    def test_milp(self):
        r=self.api.post('/api/allocation/',{'method':'milp','commit':False},format='json');self.assertEqual(r.status_code,200);self.assertEqual(r.json()['occupied'],110);self.assertTrue(r.json()['optimal']);self.assertEqual(Enrollment.objects.count(),0)
