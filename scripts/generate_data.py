import sys
import os
from datetime import datetime, date
from random import randint, choice
from openpyxl import Workbook, load_workbook

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')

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
    wb = load_workbook(file_path)
    ws = wb.active
    if ws.max_row <= 1:
        wb.close()
        return 1
    last_id = ws.cell(row=ws.max_row, column=1).value
    wb.close()
    return (last_id if last_id else 0) + 1

def read_all(file_name: str):
    ensure_excel_files()
    file_path = EXCEL_FILES[file_name]
    wb = load_workbook(file_path)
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

def find_one(file_name: str, **kwargs):
    all_items = read_all(file_name)
    for item in all_items:
        match = True
        for key, value in kwargs.items():
            if item.get(key) != value:
                match = False
                break
        if match:
            return item
    return None

def create(file_name: str, data: dict):
    ensure_excel_files()
    file_path = EXCEL_FILES[file_name]
    wb = load_workbook(file_path)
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

FIRST_NAMES = [
    '伟', '芳', '娜', '秀英', '敏', '静', '丽', '强', '磊', '军',
    '洋', '勇', '艳', '杰', '娟', '涛', '明', '超', '秀兰', '霞',
    '平', '刚', '桂英', '文', '华', '玲', '辉', '鑫', '斌', '波',
    '宇', '浩', '凯', '健', '俊', '帅', '颖', '慧', '佳', '悦',
    '婷', '雪', '倩', '琳', '欣', '怡', '睿', '晨', '阳', '航'
]

LAST_NAMES = [
    '王', '李', '张', '刘', '陈', '杨', '黄', '赵', '周', '吴',
    '徐', '孙', '马', '朱', '胡', '郭', '何', '林', '罗', '高',
    '郑', '梁', '谢', '宋', '唐', '许', '邓', '冯', '韩', '曹',
    '曾', '彭', '萧', '蔡', '潘', '田', '董', '袁', '于', '余',
    '叶', '蒋', '杜', '苏', '魏', '程', '吕', '丁', '沈', '任'
]

GRADES = ['高一', '高二', '高三']
CLASSES_PER_GRADE = 5
STUDENTS_PER_CLASS = 35

SUBJECTS = [
    {'name': '语文', 'code': 'CHN', 'full_score': 150},
    {'name': '数学', 'code': 'MATH', 'full_score': 150},
    {'name': '英语', 'code': 'ENG', 'full_score': 150},
    {'name': '历史', 'code': 'HIST', 'full_score': 100},
    {'name': '物理', 'code': 'PHY', 'full_score': 100},
    {'name': '化学', 'code': 'CHEM', 'full_score': 100},
    {'name': '地理', 'code': 'GEO', 'full_score': 100},
    {'name': '生物', 'code': 'BIO', 'full_score': 100},
    {'name': '政治', 'code': 'POL', 'full_score': 100},
]

def generate_name():
    last = choice(LAST_NAMES)
    first = choice(FIRST_NAMES)
    if randint(0, 1) == 1:
        first += choice(FIRST_NAMES)
    return last + first

def generate_score(full_score):
    base = full_score * 0.6
    variance = full_score * 0.35
    score = int(base + randint(-int(variance), int(variance)))
    return max(0, min(full_score, score))

def generate_student_id(grade, class_num, student_num):
    grade_map = {'高一': '1', '高二': '2', '高三': '3'}
    return f'{grade_map[grade]}{class_num:02d}{student_num:02d}'

def init_data():
    print('确保Excel文件存在...')
    ensure_excel_files()
    
    print('创建默认用户...')
    admin_user = find_one('users', username='admin')
    if not admin_user:
        from werkzeug.security import generate_password_hash
        create('users', {
            'username': 'admin',
            'email': 'admin@example.com',
            'password_hash': generate_password_hash('admin123'),
            'role': 'admin'
        })
        print('  - admin 用户已创建 (密码: admin123)')
    
    teacher_user = find_one('users', username='teacher')
    if not teacher_user:
        from werkzeug.security import generate_password_hash
        create('users', {
            'username': 'teacher',
            'email': 'teacher@example.com',
            'password_hash': generate_password_hash('teacher123'),
            'role': 'teacher'
        })
        print('  - teacher 用户已创建 (密码: teacher123)')
    
    print('创建科目...')
    subjects = []
    for subj_data in SUBJECTS:
        existing = find_one('subjects', code=subj_data['code'])
        if existing:
            subjects.append(existing)
        else:
            new_subj = create('subjects', subj_data)
            subjects.append(new_subj)
            print(f'  - {subj_data["name"]} 已创建')
    
    print('设置默认及格线...')
    for subj_data in SUBJECTS:
        key = f'pass_score_{subj_data["code"]}'
        pass_score = int(subj_data['full_score'] * 0.6)
        if not find_one('settings', key=key):
            create('settings', {'key': key, 'value': str(pass_score)})
    print('  - 及格线已设置 (满分的60%)')
    
    print('创建班级...')
    classes = []
    for grade in GRADES:
        for class_num in range(1, CLASSES_PER_GRADE + 1):
            class_name = f'{grade}{class_num}班'
            existing = find_one('classes', name=class_name)
            if existing:
                classes.append(existing)
            else:
                new_class = create('classes', {
                    'name': class_name,
                    'grade': grade,
                    'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
                classes.append(new_class)
                print(f'  - {class_name} 已创建')
    
    print('创建学生...')
    students = []
    student_count = 0
    for class_info in classes:
        grade = class_info['grade']
        class_num = int(class_info['name'].replace(grade, '').replace('班', ''))
        
        for student_num in range(1, STUDENTS_PER_CLASS + 1):
            student_id = generate_student_id(grade, class_num, student_num)
            existing = find_one('students', student_id=student_id)
            
            if existing:
                students.append(existing)
            else:
                name = generate_name()
                gender = '男' if randint(0, 1) == 1 else '女'
                birth_year = 2008 if grade == '高一' else (2007 if grade == '高二' else 2006)
                birth_month = randint(1, 12)
                birth_day = randint(1, 28)
                date_of_birth = f'{birth_year}-{birth_month:02d}-{birth_day:02d}'
                
                new_student = create('students', {
                    'student_id': student_id,
                    'name': name,
                    'gender': gender,
                    'date_of_birth': date_of_birth,
                    'class_id': class_info['id'],
                    'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
                students.append(new_student)
                student_count += 1
                if student_count % 50 == 0:
                    print(f'  - 已创建 {student_count} 名学生')
    
    print(f'  - 共创建 {student_count} 名学生')
    
    print('创建成绩...')
    exam_date = date(2026, 1, 15).strftime('%Y-%m-%d')
    score_count = 0
    
    for student in students:
        for subj in subjects:
            existing = find_one('scores', 
                student_id=student['id'],
                subject_id=subj['id'],
                exam_date=exam_date
            )
            
            if not existing:
                score_value = generate_score(subj['full_score'])
                create('scores', {
                    'student_id': student['id'],
                    'subject_id': subj['id'],
                    'score': float(score_value),
                    'exam_date': exam_date,
                    'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
                score_count += 1
                if score_count % 500 == 0:
                    print(f'  - 已创建 {score_count} 条成绩记录')
    
    print(f'  - 共创建 {score_count} 条成绩记录')
    
    print('\n数据初始化完成！')
    print(f'\n统计信息：')
    print(f'  - 年段: {len(GRADES)} 个 ({", ".join(GRADES)})')
    print(f'  - 班级: {len(classes)} 个')
    print(f'  - 学生: {len(students)} 人')
    print(f'  - 科目: {len(subjects)} 个')
    print(f'  - 成绩记录: {len(read_all("scores"))} 条')
    print(f'\n登录账号：')
    print(f'  - 管理员: admin / admin123')
    print(f'  - 教师: teacher / teacher123')

if __name__ == '__main__':
    init_data()
