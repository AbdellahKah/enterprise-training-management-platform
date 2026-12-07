"""Conservative planning mutations: do not invalidate existing enrollments."""
from datetime import date
from django.db import transaction, IntegrityError
from django.http import HttpResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Employee, Session, Eligibility, Completion, Enrollment, AllocationLock
from .engine import normalize
from .reports import summaries, workbook, invitations


def text_field(data,key):
    v=data.get(key)
    if not isinstance(v,str) or not v.strip() or len(v.strip())>100: raise ValueError(f'invalid {key}')
    return v.strip()

@api_view(['GET','POST'])
def planning(request):
    if request.method=='GET':
        return Response(list(Session.objects.order_by('start','id').values()))
    try:
        sid=text_field(request.data,'id').upper();module=text_field(request.data,'module');start=date.fromisoformat(text_field(request.data,'start'));end=date.fromisoformat(text_field(request.data,'end'));cap=request.data.get('capacity')
        if type(cap) is not int or not 1<=cap<=10000 or end<start: raise ValueError('invalid dates or capacity')
        with transaction.atomic():
            AllocationLock.objects.select_for_update().get(pk=1)
            row=Session.objects.filter(pk=sid).first()
            if row and Enrollment.objects.filter(session=row).exists(): return Response({'error':'Cannot modify a session with enrollments'},status=409)
            Session.objects.update_or_create(pk=sid,defaults={'module':module,'start':start,'end':end,'capacity':cap})
        return Response({'id':sid},status=201)
    except (ValueError,TypeError,IntegrityError) as e: return Response({'error':str(e)},status=400)

@api_view(['GET','POST'])
def eligibility(request):
    if request.method=='GET': return Response(list(Eligibility.objects.order_by('employee_id','module').values('employee_id','module')))
    try:
        p=text_field(request.data,'employee_id');module=text_field(request.data,'module');enabled=request.data.get('enabled',True)
        if type(enabled) is not bool: raise ValueError('enabled must be boolean')
        with transaction.atomic():
            AllocationLock.objects.select_for_update().get(pk=1)
            if not Employee.objects.filter(pk=p).exists(): raise ValueError('unknown employee')
            modules={normalize(m):m for m in Session.objects.order_by('module').values_list('module',flat=True)}
            key=normalize(module)
            if key not in modules: raise ValueError('unknown training module')
            matches=[r.pk for r in Eligibility.objects.filter(employee_id=p) if normalize(r.module)==key]
            if enabled and not matches: Eligibility.objects.create(employee_id=p,module=modules[key])
            if not enabled:
                if any(normalize(m)==key for m in Enrollment.objects.filter(employee_id=p).values_list('session__module',flat=True)): return Response({'error':'Existing enrollment prevents eligibility removal'},status=409)
                Eligibility.objects.filter(pk__in=matches).delete()
        return Response({'employee_id':p,'module':modules[key],'enabled':enabled})
    except (ValueError,TypeError,IntegrityError) as e: return Response({'error':str(e)},status=400)

@api_view(['DELETE'])
def cancel(request,pk):
    with transaction.atomic():
        AllocationLock.objects.select_for_update().get(pk=1)
        row=Enrollment.objects.select_for_update().filter(pk=pk).first()
        if not row: return Response({'error':'not found'},status=404)
        if row.attendance!='PENDING' or row.score is not None: return Response({'error':'Cannot cancel recorded attendance'},status=409)
        row.delete()
    return Response(status=204)


def report_rows(session=None):
    q=Enrollment.objects.select_related('employee','session').order_by('session_id','employee_id')
    if session: q=q.filter(session_id=session)
    return [{'employee_id':r.employee_id,'name':r.employee.name,'department':r.employee.department,'session_id':r.session_id,'module':r.session.module,'start':str(r.session.start),'end':str(r.session.end),'attendance':r.attendance,'score':r.score} for r in q]

@api_view(['GET'])
def metrics(request): return Response(summaries(report_rows()))

@api_view(['GET'])
def excel(request):
    r=HttpResponse(workbook(report_rows()),content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');r['Content-Disposition']='attachment; filename="training-report.xlsx"';return r

@api_view(['GET'])
def pdf(request):
    sid=request.query_params.get('session')
    if not sid or not Session.objects.filter(pk=sid).exists(): return Response({'error':'select a valid session'},status=400)
    r=HttpResponse(invitations(report_rows(sid)),content_type='application/pdf');r['Content-Disposition']='attachment; filename="training-invitations.pdf"';return r
