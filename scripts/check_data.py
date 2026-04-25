import os
from openpyxl import load_workbook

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

print('=== 数据文件检查 ===')

users = read_excel(files['users'])
print(f'用户数量: {len(users)}')
for u in users:
    print(f'  - {u["username"]} ({u["role"]})')

classes = read_excel(files['classes'])
print(f'\n班级数量: {len(classes)}')
for c in classes[:5]:
    print(f'  - {c["name"]} ({c["grade"]})')

students = read_excel(files['students'])
print(f'\n学生数量: {len(students)}')
for s in students[:5]:
    print(f'  - {s["student_id"]} {s["name"]}')

subjects = read_excel(files['subjects'])
print(f'\n科目数量: {len(subjects)}')
for s in subjects:
    print(f'  - {s["name"]} (满分: {s["full_score"]})')

scores = read_excel(files['scores'])
print(f'\n成绩数量: {len(scores)}')
if scores:
    print(f'  示例成绩: 学生ID={scores[0]["student_id"]}, 科目ID={scores[0]["subject_id"]}, 分数={scores[0]["score"]}')

settings = read_excel(files['settings'])
print(f'\n设置数量: {len(settings)}')
for s in settings[:5]:
    print(f'  - {s["key"]}: {s["value"]}')

print('\n=== 数据统计 ===')
print(f'总学生数: {len(students)}')
print(f'总班级数: {len(classes)}')
print(f'总科目数: {len(subjects)}')
print(f'总成绩记录数: {len(scores)}')
print(f'理论成绩记录数: {len(students)} × {len(subjects)} = {len(students) * len(subjects)}')

if len(scores) < len(students) * len(subjects):
    print(f'\n⚠️ 注意: 成绩记录不完整，只有 {len(scores)} 条，应该有 {len(students) * len(subjects)} 条')
else:
    print(f'\n✅ 成绩记录完整')

print('\n=== 检查完成 ===')
