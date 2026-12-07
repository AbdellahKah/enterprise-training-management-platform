from django.db import transaction, IntegrityError
from django.db.models import Count
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Employee,Session,Eligibility,Completion,Enrollment,AllocationLock
from .engine import allocate
from .imports import parse_upload


def compute(method="greedy"):
    from .optimizer import optimize
    engine = optimize if method == "milp" else allocate
    employees=list(Employee.objects.order_by('id').values())
    sessions=list(Session.objects.order_by('id').values())
    for s in sessions: s['start']=s['start'].isoformat(); s['end']=s['end'].isoformat()
    return engine(employees,sessions,list(Eligibility.objects.values_list('employee_id','module')),list(Completion.objects.values_list('employee_id','module')),list(Enrollment.objects.values_list('employee_id','session_id')))

@api_view(['GET'])
def overview(request):
    sessions=list(Session.objects.annotate(allocated=Count('enrollment')).order_by('start').values())
    employees=Employee.objects.count(); enrollments=Enrollment.objects.count()
    return Response({'employees':employees,'sessions':sessions,'enrollments':enrollments,'capacity':sum(s['capacity'] for s in sessions),'present':Enrollment.objects.filter(attendance='PRESENT').count(),'evaluated':Enrollment.objects.filter(score__isnull=False).count()})

@api_view(['POST'])
def allocation(request):
    commit=request.data.get('commit',False)
    method=request.data.get('method','greedy')
    if method not in ('greedy','milp'): return Response({'error':'invalid allocation method'},status=400)
    if type(commit) is not bool: return Response({'error':'commit must be boolean'},status=400)
    with transaction.atomic():
        # PostgreSQL serializes writers; SQLite is a single-user demo backend.
        AllocationLock.objects.select_for_update().get(pk=1)
        result=compute(method)
        if commit: Enrollment.objects.bulk_create([Enrollment(employee_id=p,session_id=s) for p,s in result['allocations']])
    return Response({**result,'committed':commit})

@api_view(['GET'])
def enrollments(request):
    return Response(list(Enrollment.objects.order_by('session_id','employee_id').values('id','employee_id','employee__name','session_id','session__module','attendance','score')))

@api_view(['PATCH'])
def attendance(request,pk):
    attendance=request.data.get('attendance'); score=request.data.get('score')
    if attendance not in {'PENDING','PRESENT','ABSENT'} or (score is not None and (type(score) is not int or not 0<=score<=100 or attendance!='PRESENT')):
        return Response({'error':'invalid attendance/score; only present employees may have a score (0–100)'},status=400)
    with transaction.atomic():
        row=Enrollment.objects.select_for_update().filter(pk=pk).first()
        if not row: return Response({'error':'not found'},status=404)
        row.attendance=attendance; row.score=score; row.save(update_fields=['attendance','score'])
    return Response({'id':pk,'attendance':attendance,'score':score})

@api_view(['GET'])
def employees(request):
    return Response(list(Employee.objects.order_by('id').values()))


@api_view(['POST'])
def employee_import(request):
    return import_employees(request, commit=False)


@api_view(['POST'])
def employee_import_commit(request):
    return import_employees(request, commit=True)


def import_employees(request, commit):
    f = request.FILES.get('file')
    if not f:
        return Response({'error': 'file required'}, status=400)
    try:
        rows, errors = parse_upload(f.name, f.read(2_000_001))
    except (ValueError, UnicodeError, OSError, KeyError):
        return Response({'error': 'Invalid or oversized CSV/XLSX; use the documented headers.'}, status=400)
    except Exception:
        return Response({'error': 'Unable to parse workbook.'}, status=400)
    try:
        with transaction.atomic():
            AllocationLock.objects.select_for_update().get(pk=1)
            existing = set(Employee.objects.filter(id__in=[r['id'] for r in rows]).values_list('id', flat=True))
            if existing:
                errors.append(f'{len(existing)} identifiers already exist')
            if not rows:
                errors.append('No valid employee rows')
            inserted = 0
            if commit and not errors:
                Employee.objects.bulk_create([Employee(**r) for r in rows])
                inserted = len(rows)
    except IntegrityError:
        return Response({'error': 'Conflicting employee identifiers; no rows imported.'}, status=409)
    return Response({'valid_rows': len(rows), 'new_rows': len(rows)-len(existing),
                     'errors': errors, 'committed': bool(commit and not errors),
                     'inserted': inserted, 'sample': rows[:10]}, status=400 if commit and errors else 200)
