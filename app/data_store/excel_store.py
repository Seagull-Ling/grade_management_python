import os
import openpyxl
from openpyxl import Workbook
from datetime import datetime
from typing import List, Optional, Dict, Any

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data')

EXCEL_FILES = {
    'users': os.path.join(DATA_DIR, 'users.xlsx'),
    'classes': os.path.join(DATA_DIR, 'classes.xlsx'),
    'students': os.path.join(DATA_DIR, 'students.xlsx'),
    'subjects': os.path.join(DATA_DIR, 'subjects.xlsx'),
    'scores': os.path.join(DATA_DIR, 'scores.xlsx'),
    'settings': os.path.join(DATA_DIR, 'settings.xlsx'),
}

FILE_SCHEMAS = {
    'users': ['id', 'username', 'email', 'password_hash', 'role'],
    'classes': ['id', 'name', 'grade', 'created_at'],
    'students': ['id', 'student_id', 'name', 'gender', 'date_of_birth', 'class_id', 'created_at'],
    'subjects': ['id', 'name', 'code', 'full_score'],
    'scores': ['id', 'student_id', 'subject_id', 'score', 'exam_date', 'created_at'],
    'settings': ['id', 'key', 'value'],
}

def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def ensure_excel_files():
    ensure_data_dir()
    for file_name, file_path in EXCEL_FILES.items():
        if not os.path.exists(file_path):
            wb = Workbook()
            ws = wb.active
            ws.append(FILE_SCHEMAS[file_name])
            wb.save(file_path)

def get_next_id(file_name: str) -> int:
    ensure_excel_files()
    file_path = EXCEL_FILES[file_name]
    wb = openpyxl.load_workbook(file_path)
    ws = wb.active
    if ws.max_row <= 1:
        return 1
    last_id = ws.cell(row=ws.max_row, column=1).value
    wb.close()
    return (last_id if last_id else 0) + 1

def read_all(file_name: str) -> List[Dict[str, Any]]:
    ensure_excel_files()
    file_path = EXCEL_FILES[file_name]
    wb = openpyxl.load_workbook(file_path)
    ws = wb.active
    result = []
    headers = [cell.value for cell in ws[1]]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        item = {}
        for i, header in enumerate(headers):
            item[header] = row[i] if i < len(row) else None
        result.append(item)
    wb.close()
    return result

def read_by_id(file_name: str, id: int) -> Optional[Dict[str, Any]]:
    ensure_excel_files()
    file_path = EXCEL_FILES[file_name]
    wb = openpyxl.load_workbook(file_path)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] == id:
            item = {}
            for i, header in enumerate(headers):
                item[header] = row[i] if i < len(row) else None
            wb.close()
            return item
    wb.close()
    return None

def create(file_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
    ensure_excel_files()
    file_path = EXCEL_FILES[file_name]
    wb = openpyxl.load_workbook(file_path)
    ws = wb.active
    next_id = get_next_id(file_name)
    data['id'] = next_id
    headers = FILE_SCHEMAS[file_name]
    row_data = []
    for header in headers:
        value = data.get(header)
        if isinstance(value, datetime):
            value = value.strftime('%Y-%m-%d %H:%M:%S')
        row_data.append(value)
    ws.append(row_data)
    wb.save(file_path)
    wb.close()
    return data

def update(file_name: str, id: int, data: Dict[str, Any]) -> bool:
    ensure_excel_files()
    file_path = EXCEL_FILES[file_name]
    wb = openpyxl.load_workbook(file_path)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    for row_idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
        if row[0].value == id:
            for key, value in data.items():
                if key in headers:
                    col_idx = headers.index(key) + 1
                    if isinstance(value, datetime):
                        value = value.strftime('%Y-%m-%d %H:%M:%S')
                    ws.cell(row=row_idx, column=col_idx, value=value)
            wb.save(file_path)
            wb.close()
            return True
    wb.close()
    return False

def delete(file_name: str, id: int) -> bool:
    ensure_excel_files()
    file_path = EXCEL_FILES[file_name]
    wb = openpyxl.load_workbook(file_path)
    ws = wb.active
    for row_idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
        if row[0].value == id:
            ws.delete_rows(row_idx)
            wb.save(file_path)
            wb.close()
            return True
    wb.close()
    return False

def filter_by(file_name: str, **kwargs) -> List[Dict[str, Any]]:
    all_items = read_all(file_name)
    result = []
    for item in all_items:
        match = True
        for key, value in kwargs.items():
            if item.get(key) != value:
                match = False
                break
        if match:
            result.append(item)
    return result

def find_one(file_name: str, **kwargs) -> Optional[Dict[str, Any]]:
    items = filter_by(file_name, **kwargs)
    return items[0] if items else None

def count(file_name: str) -> int:
    return len(read_all(file_name))
