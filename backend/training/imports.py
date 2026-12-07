"""Validate synthetic employee input before writing any records."""
import csv
import io

FIELDS = ('id','name','department','team','category')


def validate_rows(rows):
    result, errors, seen = [], [], set()
    for i, row in enumerate(rows, 2):
        values = {k: str(row.get(k) or '').strip() for k in FIELDS}
        values['id'] = values['id'].upper()
        missing = [k for k,v in values.items() if not v]
        if missing: errors.append(f'Row {i}: missing {", ".join(missing)}'); continue
        if any(len(v)>100 for v in values.values()): errors.append(f'Row {i}: field exceeds 100 characters'); continue
        if not values['id'].isascii() or not values['id'].replace('-','').replace('_','').isalnum():
            errors.append(f'Row {i}: invalid identifier'); continue
        if values['id'] in seen: errors.append(f'Row {i}: duplicate identifier'); continue
        seen.add(values['id']); result.append(values)
    return result, errors


def parse_upload(name, raw):
    if len(raw)>2_000_000: raise ValueError('file exceeds 2 MB')
    if name.lower().endswith('.csv'):
        reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
        if not reader.fieldnames or not set(FIELDS)<=set(reader.fieldnames): raise ValueError('required headers: '+', '.join(FIELDS))
        rows = list(reader)
    elif name.lower().endswith('.xlsx'):
        from openpyxl import load_workbook
        wb=load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        try:
            it=wb.active.iter_rows(values_only=True); headers=next(it, ())
            if not set(FIELDS)<=set(headers): raise ValueError('required headers: '+', '.join(FIELDS))
            rows=[]
            for row in it:
                if len(rows)>=10000: raise ValueError('maximum 10000 rows')
                if any(v is not None for v in row): rows.append(dict(zip(headers,row)))
        finally: wb.close()
    else: raise ValueError('use CSV or XLSX')
    if len(rows)>10000: raise ValueError('maximum 10000 rows')
    return validate_rows(rows)
