from django.db import models

class Employee(models.Model):
    id=models.CharField(primary_key=True,max_length=100)
    name=models.CharField(max_length=100)
    department=models.CharField(max_length=100)
    team=models.CharField(max_length=100)
    category=models.CharField(max_length=100)

class Session(models.Model):
    id=models.CharField(primary_key=True,max_length=100)
    module=models.CharField(max_length=100)
    start=models.DateField()
    end=models.DateField()
    capacity=models.PositiveIntegerField()

class Eligibility(models.Model):
    employee=models.ForeignKey(Employee,on_delete=models.CASCADE)
    module=models.CharField(max_length=100)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['employee','module'],name='unique_eligibility')]

class Completion(models.Model):
    employee=models.ForeignKey(Employee,on_delete=models.CASCADE)
    module=models.CharField(max_length=100)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['employee','module'],name='unique_completion')]

class Enrollment(models.Model):
    employee=models.ForeignKey(Employee,on_delete=models.CASCADE)
    session=models.ForeignKey(Session,on_delete=models.CASCADE)
    attendance=models.CharField(max_length=12,choices=[('PENDING','Pending'),('PRESENT','Present'),('ABSENT','Absent')],default='PENDING')
    score=models.PositiveSmallIntegerField(null=True,blank=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['employee','session'],name='unique_enrollment'),models.CheckConstraint(condition=models.Q(score__isnull=True)|models.Q(score__lte=100),name='valid_score')]

class AllocationLock(models.Model):
    id=models.PositiveSmallIntegerField(primary_key=True,default=1)
