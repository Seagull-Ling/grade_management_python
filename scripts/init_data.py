import sys
import os
from datetime import datetime, date
from random import randint, choice

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.data_store import (
    UserModel, ClassModel, StudentModel, SubjectModel, ScoreModel, SettingsModel,
    ensure_excel_files
)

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
    admin_user = UserModel.find_one(username='admin')
    if not admin_user:
        from werkzeug.security import generate_password_hash
        UserModel.create({
            'username': 'admin',
            'email': 'admin@example.com',
            'password_hash': generate_password_hash('admin123'),
            'role': 'admin'
        })
        print('  - admin 用户已创建 (密码: admin123)')
    
    teacher_user = UserModel.find_one(username='teacher')
    if not teacher_user:
        from werkzeug.security import generate_password_hash
        UserModel.create({
            'username': 'teacher',
            'email': 'teacher@example.com',
            'password_hash': generate_password_hash('teacher123'),
            'role': 'teacher'
        })
        print('  - teacher 用户已创建 (密码: teacher123)')
    
    print('创建科目...')
    subjects = []
    for subj_data in SUBJECTS:
        existing = SubjectModel.find_one(code=subj_data['code'])
        if existing:
            subjects.append(existing)
        else:
            new_subj = SubjectModel.create(subj_data)
            subjects.append(new_subj)
            print(f'  - {subj_data["name"]} 已创建')
    
    print('设置默认及格线...')
    for subj_data in SUBJECTS:
        key = f'pass_score_{subj_data["code"]}'
        pass_score = int(subj_data['full_score'] * 0.6)
        if not SettingsModel.find_one(key=key):
            SettingsModel.set_setting(key, pass_score)
    print('  - 及格线已设置 (满分的60%)')
    
    print('创建班级...')
    classes = []
    for grade in GRADES:
        for class_num in range(1, CLASSES_PER_GRADE + 1):
            class_name = f'{grade}{class_num}班'
            existing = ClassModel.find_one(name=class_name)
            if existing:
                classes.append(existing)
            else:
                new_class = ClassModel.create({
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
            existing = StudentModel.find_one(student_id=student_id)
            
            if existing:
                students.append(existing)
            else:
                name = generate_name()
                gender = '男' if randint(0, 1) == 1 else '女'
                birth_year = 2008 if grade == '高一' else (2007 if grade == '高二' else 2006)
                birth_month = randint(1, 12)
                birth_day = randint(1, 28)
                date_of_birth = f'{birth_year}-{birth_month:02d}-{birth_day:02d}'
                
                new_student = StudentModel.create({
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
            existing = ScoreModel.find_one(
                student_id=student['id'],
                subject_id=subj['id'],
                exam_date=exam_date
            )
            
            if not existing:
                score_value = generate_score(subj['full_score'])
                ScoreModel.create({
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
    print(f'  - 成绩记录: {len(ScoreModel.all())} 条')
    print(f'\n登录账号：')
    print(f'  - 管理员: admin / admin123')
    print(f'  - 教师: teacher / teacher123')

if __name__ == '__main__':
    init_data()
