from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from training.models import Employee,Session,Eligibility,Completion,AllocationLock
from training.synthetic import scenario

class Command(BaseCommand):
    help='Seed an empty demo database; never overwrite existing records.'
    @transaction.atomic
    def handle(self,*args,**kwargs):
        AllocationLock.objects.select_for_update().get(pk=1)
        if Employee.objects.exists() or Session.objects.exists(): raise CommandError('Database is not empty; seed refused.')
        employees,sessions,allowed,completed=scenario()
        Employee.objects.bulk_create([Employee(**r) for r in employees])
        Session.objects.bulk_create([Session(**r) for r in sessions])
        Eligibility.objects.bulk_create([Eligibility(employee_id=p,module=m) for p,m in allowed])
        Completion.objects.bulk_create([Completion(employee_id=p,module=m) for p,m in completed])
        self.stdout.write(self.style.SUCCESS(f'Seeded {len(employees)} fictional employees and {len(sessions)} sessions.'))
