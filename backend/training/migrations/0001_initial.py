from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial=True
    dependencies=[]
    operations=[
        migrations.CreateModel(name='Employee',fields=[('id',models.CharField(primary_key=True,max_length=100,serialize=False)),('name',models.CharField(max_length=100)),('department',models.CharField(max_length=100)),('team',models.CharField(max_length=100)),('category',models.CharField(max_length=100))]),
        migrations.CreateModel(name='Session',fields=[('id',models.CharField(primary_key=True,max_length=100,serialize=False)),('module',models.CharField(max_length=100)),('start',models.DateField()),('end',models.DateField()),('capacity',models.PositiveIntegerField())]),
        migrations.CreateModel(name='AllocationLock',fields=[('id',models.PositiveSmallIntegerField(primary_key=True,default=1,serialize=False))]),
        *[migrations.CreateModel(name=n,fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('module',models.CharField(max_length=100)),('employee',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,to='training.employee'))],options={'constraints':[models.UniqueConstraint(fields=['employee','module'],name='unique_'+n.lower())]}) for n in ['Eligibility','Completion']],
        migrations.CreateModel(name='Enrollment',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('attendance',models.CharField(max_length=12,choices=[('PENDING','Pending'),('PRESENT','Present'),('ABSENT','Absent')],default='PENDING')),('score',models.PositiveSmallIntegerField(null=True,blank=True)),('employee',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,to='training.employee')),('session',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,to='training.session'))],options={'constraints':[models.UniqueConstraint(fields=['employee','session'],name='unique_enrollment'),models.CheckConstraint(condition=models.Q(score__isnull=True)|models.Q(score__lte=100),name='valid_score')]}),
        migrations.RunSQL('INSERT INTO training_allocationlock (id) VALUES (1)',reverse_sql='DELETE FROM training_allocationlock WHERE id=1'),
    ]
