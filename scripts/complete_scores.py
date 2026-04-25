import os
from openpyxl import load_workbook, Workbook
from datetime import datetime
from random import randint

data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')

files = {
    'users': os.path.join(data_dir, 'users.xlsx'),
    'classes': os.path.join(data_dir, 'classes.xlsx'),
    'students': os.path.join(data_dir, 'students.xlsx'),
    'subjects': os.path.join(data_dir, 'subjects.xlsx'),
    'scores': os.path.join(data_dir, 'scores.xlsx'),
    'settings': os.path.join(data_dir, 'settings.xlsx'),
}

def read_excel(file_path):
    if not os.path.exists(file_path):
        return []
    wb = load_workbook(file_path)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    result = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        item = {}
        for i, header in enumerate(headers):
            item[header] = row[i] if i < len(row) else None
        result.append(item)
    wb.close()
    return result

def get_next_id(file_path):
    if not os.path.exists(file_path):
        return 1
    wb = load_workbook(file_path)
    ws = wb.active
    if ws.max_row <= 1:
        wb.close()
        return 1
    last_id = ws.cell(row=ws.max_row, column=1).value
    wb.close()
    return (last_id if last_id else 0) + 1

def append_to_excel(file_path, data_list):
    if not os.path.exists(file_path):
        return False
    wb = load_workbook(file_path)
    ws = wb.active
    next_id = get_next_id(file_path)
    headers = [cell.value for cell in ws[1]]
    
    for data in data_list:
        data['id'] = next_id
        row_data = []
        for header in headers:
            value = data.get(header)
            if isinstance(value, datetime):
                value = value.strftime('%Y-%m-%d %H:%M:%S')
            row_data.append(value)
        ws.append(row_data)
        next_id += 1
    
    wb.save(file_path)
    wb.close()
    return True

def generate_score(full_score):
    base = full_score * 0.6
    variance = full_score * 0.35
    score = int(base + randint(-int(variance), int(variance)))
    return max(0, min(full_score, score))

print('=== 补全成绩数据 ===')

students = read_excel(files['students'])
subjects = read_excel(files['subjects'])
existing_scores = read_excel(files['scores'])

print(f'学生数量: {len(students)}')
print(f'科目数量: {len(subjects)}')
print(f'已有成绩记录: {len(existing_scores)}')
print(f'理论成绩记录数: {len(students) * len(subjects)}')

existing_score_keys = set()
for s in existing_scores:
    key = (s['student_id'], s['subject_id'], s['exam_date'])
    existing_score_keys.add(key)

exam_date = '2026-01-15'
new_scores = []

for student in students:
    for subject in subjects:
        key = (student['id'], subject['id'], exam_date)
        if key not in existing_score_keys:
            score_value = generate_score(subject['full_score'])
            new_scores.append({
                'student_id': student['id'],
                'subject_id': subject['id'],
                'score': float(score_value),
                'exam_date': exam_date,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })

if new_scores:
    print(f'需要添加的成绩记录: {len(new_scores)}')
    print('正在添加...')
    
    batch_size = 100
    for i in range(0, len(new_scores), batch_size):
        batch = new_scores[i:i+batch_size]
        append_to_excel(files['scores'], batch)
        print(f'  已添加 {min(i+batch_size, len(new_scores))} 条...')
    
    print('成绩补全完成!')
else:
    print('成绩数据已完整，无需补全。')

scores = read_excel(files['scores'])
print(f'\n最终成绩记录数: {len(scores)}')
