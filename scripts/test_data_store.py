import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.data_store.excel_store import (
    read_all, read_by_id, create, update, delete, 
    filter_by, find_one, count, get_next_id,
    ensure_data_dir, ensure_excel_files, DATA_DIR, EXCEL_FILES
)
from app.data_store.models import (
    BaseModel, UserModel, ClassModel, StudentModel, 
    SubjectModel, ScoreModel, SettingsModel
)

print('=== 测试数据访问层 ===')

users = UserModel.all()
print(f'用户数量: {len(users)}')
for u in users:
    print(f'  - {u["username"]} ({u["role"]})')

classes = ClassModel.all()
print(f'\n班级数量: {len(classes)}')
for c in classes[:5]:
    print(f'  - {c["name"]} ({c["grade"]})')

students = StudentModel.all()
print(f'\n学生数量: {len(students)}')
for s in students[:5]:
    print(f'  - {s["student_id"]} {s["name"]}')

subjects = SubjectModel.all()
print(f'\n科目数量: {len(subjects)}')
for s in subjects:
    print(f'  - {s["name"]} (满分: {s["full_score"]})')

scores = ScoreModel.all()
print(f'\n成绩数量: {len(scores)}')

settings = SettingsModel.all()
print(f'\n设置数量: {len(settings)}')
for s in settings[:5]:
    print(f'  - {s["key"]}: {s["value"]}')

print('\n=== 数据访问层测试完成 ===')
