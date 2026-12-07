"""Pure reporting functions; all output generated on demand in memory."""
from collections import defaultdict
from io import BytesIO


def summaries(rows):
    groups=defaultdict(lambda:{'enrollments':0,'present':0,'absent':0,'evaluated':0,'score_sum':0})
    for r in rows:
        g=groups[r['department']];g['enrollments']+=1
        g['present']+=r['attendance']=='PRESENT';g['absent']+=r['attendance']=='ABSENT'
        if r['score'] is not None: g['evaluated']+=1;g['score_sum']+=r['score']
    return [{'department':d,**g,'attendance_rate':g['present']/(g['present']+g['absent']) if g['present']+g['absent'] else None,'average_score':g['score_sum']/g['evaluated'] if g['evaluated'] else None} for d,g in sorted(groups.items())]


def workbook(rows):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    wb=Workbook(); ws=wb.active;ws.title='Enrollments'
    fields=['employee_id','name','department','session_id','module','start','end','attendance','score']
    ws.append(fields)
    def safe(v): return "'"+v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v
    for r in rows: ws.append([safe(r[k]) for k in fields])
    ws2=wb.create_sheet('Department KPIs'); fields=['department','enrollments','present','absent','evaluated','attendance_rate','average_score'];ws2.append(fields)
    for r in summaries(rows): ws2.append([safe(r[k]) for k in fields]);ws2.cell(ws2.max_row,6).number_format='0.0%'
    for sheet in wb:
        sheet.freeze_panes='A2';sheet.auto_filter.ref=sheet.dimensions
        for c in sheet[1]: c.fill=PatternFill('solid',fgColor='18384A');c.font=Font(color='FFFFFF',bold=True)
        for col in sheet.columns: sheet.column_dimensions[col[0].column_letter].width=min(45,max(15,max(len(str(c.value or '')) for c in col)+2))
    out=BytesIO();wb.save(out);wb.close();return out.getvalue()


def invitations(rows):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import simpleSplit
    out=BytesIO(); c=canvas.Canvas(out,pagesize=A4);w,h=A4
    for r in rows:
        c.setFont('Helvetica-Bold',20);c.drawString(45,h-65,'Training invitation')
        c.setFont('Helvetica',11);y=h-100
        for line in ['SYNTHETIC PORTFOLIO DEMONSTRATION — NOT AN OFFICIAL NOTICE',f"Participant: {r['name']} ({r['employee_id']})",f"Department: {r['department']}",f"Training: {r['module']}",f"Session: {r['session_id']}",f"Dates: {r['start']} to {r['end']}",'Please consult the training coordinator for practical arrangements.']:
            for part in simpleSplit(line,'Helvetica',11,w-90): c.drawString(45,y,part);y-=18
            y-=12
        c.showPage()
    if not rows: c.drawString(45,h-65,'No enrollments in the selected session.');c.showPage()
    c.save();return out.getvalue()
