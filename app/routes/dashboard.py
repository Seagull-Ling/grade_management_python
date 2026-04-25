from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app.models.class_ import Class
from app.models.student import Student
from app.models.subject import Subject
from app.models.score import Score
from app.utils.decorators import teacher_required
from app import db
from app.forms.class_ import ClassForm
from app.forms.student import StudentForm
from app.forms.score import ScoreForm
from datetime import datetime, date
from collections import defaultdict
from app.data_store import SettingsModel, StudentModel, ScoreModel, SubjectModel, ClassModel

bp = Blueprint('dashboard', __name__)

@bp.route('/')
@login_required
def index():
    total_students = Student.query().count()
    total_classes = Class.query().count()
    total_subjects = Subject.query().count()
    recent_scores = Score.query().all()
    recent_scores = sorted(recent_scores, key=lambda x: x.created_at if x.created_at else datetime.min, reverse=True)[:5]
    
    return render_template('dashboard/index.html',
                         total_students=total_students,
                         total_classes=total_classes,
                         total_subjects=total_subjects,
                         recent_scores=recent_scores)

@bp.route('/classes')
@login_required
@teacher_required
def classes():
    page = request.args.get('page', 1, type=int)
    pagination = Class.query().paginate(
        page=page, per_page=10, error_out=False)
    return render_template('dashboard/classes.html', pagination=pagination)

@bp.route('/students')
@login_required
@teacher_required
def students():
    page = request.args.get('page', 1, type=int)
    class_id = request.args.get('class_id', type=int)
    
    query = Student.query()
    if class_id:
        query = query.filter_by(class_id=class_id)
        
    pagination = query.paginate(
        page=page, per_page=10, error_out=False)
    classes = Class.query().all()
    
    return render_template('dashboard/students.html', 
                         pagination=pagination,
                         classes=classes,
                         current_class=class_id)

@bp.route('/scores')
@login_required
@teacher_required
def scores():
    page = request.args.get('page', 1, type=int)
    class_id = request.args.get('class_id', type=int)
    exam_date_str = request.args.get('exam_date')
    
    all_scores = Score.query().all()
    exam_dates = sorted(list(set(s.exam_date for s in all_scores if s.exam_date)), reverse=True)
    
    query = Student.query()
    if class_id:
        query = query.filter_by(class_id=class_id)
    
    pagination = query.paginate(
        page=page, per_page=10, error_out=False)
    
    subjects = Subject.query().all()
    
    exam_date = None
    if exam_date_str:
        try:
            exam_date = datetime.strptime(exam_date_str, '%Y-%m-%d').date()
        except:
            pass
    
    student_ids = [student.id for student in pagination.items]
    scores = []
    for s in all_scores:
        if s.student_id in student_ids:
            if exam_date:
                if s.exam_date == exam_date:
                    scores.append(s)
            else:
                scores.append(s)
    
    score_dict = {
        (score.student_id, score.subject_id): score.score 
        for score in scores
    }
    
    classes = Class.query().all()
    
    return render_template('dashboard/scores.html',
                         pagination=pagination,
                         subjects=subjects,
                         classes=classes,
                         current_class=class_id,
                         exam_dates=exam_dates,
                         current_exam_date=exam_date,
                         score_dict=score_dict)

@bp.route('/class/add', methods=['GET', 'POST'])
@login_required
@teacher_required
def add_class():
    form = ClassForm()
    if form.validate_on_submit():
        class_ = Class(name=form.name.data, grade=form.grade.data)
        class_._data = {'name': form.name.data, 'grade': form.grade.data}
        db.add(class_)
        flash('班级添加成功', 'success')
        return redirect(url_for('dashboard.classes'))
    return render_template('dashboard/class_form.html', form=form)

@bp.route('/class/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@teacher_required
def edit_class(id):
    class_ = Class.query().get_or_404(id)
    form = ClassForm(obj=class_)
    if form.validate_on_submit():
        class_._data['name'] = form.name.data
        class_._data['grade'] = form.grade.data
        class_.name = form.name.data
        class_.grade = form.grade.data
        from app.data_store import ClassModel
        ClassModel.update(id, {'name': form.name.data, 'grade': form.grade.data})
        flash('班级更新成功', 'success')
        return redirect(url_for('dashboard.classes'))
    return render_template('dashboard/class_form.html', form=form)

@bp.route('/class/<int:id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete_class(id):
    class_ = Class.query().get_or_404(id)
    students = Student.query().filter_by(class_id=id).all()
    if students:
        flash('无法删除有学生的班级', 'error')
        return redirect(url_for('dashboard.classes'))
    from app.data_store import ClassModel
    ClassModel.delete(id)
    flash('班级删除成功', 'success')
    return redirect(url_for('dashboard.classes'))

@bp.route('/student/add', methods=['GET', 'POST'])
@login_required
@teacher_required
def add_student():
    form = StudentForm()
    if form.validate_on_submit():
        student = Student(
            student_id=form.student_id.data,
            name=form.name.data,
            gender=form.gender.data,
            date_of_birth=form.date_of_birth.data,
            class_id=form.class_id.data
        )
        student._data = {
            'student_id': form.student_id.data,
            'name': form.name.data,
            'gender': form.gender.data,
            'date_of_birth': form.date_of_birth.data.strftime('%Y-%m-%d') if form.date_of_birth.data else None,
            'class_id': form.class_id.data
        }
        db.add(student)
        flash('学生添加成功', 'success')
        return redirect(url_for('dashboard.students'))
    return render_template('dashboard/student_form.html', form=form)

@bp.route('/student/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@teacher_required
def edit_student(id):
    student = Student.query().get_or_404(id)
    form = StudentForm(obj=student)
    if form.validate_on_submit():
        student._data['student_id'] = form.student_id.data
        student._data['name'] = form.name.data
        student._data['gender'] = form.gender.data
        student._data['date_of_birth'] = form.date_of_birth.data.strftime('%Y-%m-%d') if form.date_of_birth.data else None
        student._data['class_id'] = form.class_id.data
        student.student_id = form.student_id.data
        student.name = form.name.data
        student.gender = form.gender.data
        student.date_of_birth = form.date_of_birth.data
        student.class_id = form.class_id.data
        from app.data_store import StudentModel
        StudentModel.update(id, student._data)
        flash('学生信息更新成功', 'success')
        return redirect(url_for('dashboard.students'))
    return render_template('dashboard/student_form.html', form=form)

@bp.route('/student/<int:id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete_student(id):
    student = Student.query().get_or_404(id)
    from app.data_store import StudentModel, ScoreModel
    scores = ScoreModel.filter_by(student_id=id)
    for score in scores:
        ScoreModel.delete(score['id'])
    StudentModel.delete(id)
    flash('学生删除成功', 'success')
    return redirect(url_for('dashboard.students'))

@bp.route('/score/add', methods=['GET', 'POST'])
@login_required
@teacher_required
def add_score():
    form = ScoreForm()
    if form.validate_on_submit():
        score = Score(
            student_id=form.student_id.data,
            subject_id=form.subject_id.data,
            score=form.score.data,
            exam_date=form.exam_date.data
        )
        score._data = {
            'student_id': form.student_id.data,
            'subject_id': form.subject_id.data,
            'score': form.score.data,
            'exam_date': form.exam_date.data.strftime('%Y-%m-%d') if form.exam_date.data else None
        }
        db.add(score)
        flash('成绩添加成功', 'success')
        return redirect(url_for('dashboard.scores'))
    return render_template('dashboard/score_form.html', form=form)

@bp.route('/score/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@teacher_required
def edit_score(id):
    score = Score.query().get_or_404(id)
    form = ScoreForm(obj=score)
    if form.validate_on_submit():
        score._data['student_id'] = form.student_id.data
        score._data['subject_id'] = form.subject_id.data
        score._data['score'] = form.score.data
        score._data['exam_date'] = form.exam_date.data.strftime('%Y-%m-%d') if form.exam_date.data else None
        score.student_id = form.student_id.data
        score.subject_id = form.subject_id.data
        score.score = form.score.data
        score.exam_date = form.exam_date.data
        from app.data_store import ScoreModel
        ScoreModel.update(id, score._data)
        flash('成绩更新成功', 'success')
        return redirect(url_for('dashboard.scores'))
    return render_template('dashboard/score_form.html', form=form)

@bp.route('/score/<int:id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete_score(id):
    score = Score.query().get_or_404(id)
    from app.data_store import ScoreModel
    ScoreModel.delete(id)
    flash('成绩删除成功', 'success')
    return redirect(url_for('dashboard.scores'))

@bp.route('/score/student/<int:student_id>', methods=['GET', 'POST'])
@login_required
@teacher_required
def score_by_student(student_id):
    student = Student.query().get_or_404(student_id)
    subjects = Subject.query().all()
    class_ = student.class_
    
    if request.method == 'POST':
        exam_date_str = request.form.get('exam_date')
        if not exam_date_str:
            flash('请选择考试日期', 'error')
            return redirect(url_for('dashboard.score_by_student', student_id=student_id))
        
        exam_date = datetime.strptime(exam_date_str, '%Y-%m-%d').date()
        
        from app.data_store import ScoreModel
        for subject in subjects:
            score_str = request.form.get(f'score_{subject.id}')
            if score_str:
                try:
                    score_value = float(score_str)
                    if 0 <= score_value <= subject.full_score:
                        existing = ScoreModel.find_one(
                            student_id=student_id,
                            subject_id=subject.id,
                            exam_date=exam_date_str
                        )
                        if existing:
                            ScoreModel.update(existing['id'], {'score': score_value})
                        else:
                            ScoreModel.create({
                                'student_id': student_id,
                                'subject_id': subject.id,
                                'score': score_value,
                                'exam_date': exam_date_str,
                                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                            })
                except ValueError:
                    pass
        
        flash('成绩保存成功', 'success')
        return redirect(url_for('dashboard.score_by_student', student_id=student_id))
    
    from app.data_store import ScoreModel
    all_scores = ScoreModel.filter_by(student_id=student_id)
    exam_dates = sorted(list(set(s['exam_date'] for s in all_scores if s['exam_date'])), reverse=True)
    
    current_exam_date = request.args.get('exam_date')
    existing_scores = {}
    if current_exam_date:
        for s in all_scores:
            if s['exam_date'] == current_exam_date:
                existing_scores[s['subject_id']] = s['score']
    
    return render_template('dashboard/score_by_student.html',
                         student=student,
                         subjects=subjects,
                         class_=class_,
                         exam_dates=exam_dates,
                         current_exam_date=current_exam_date,
                         existing_scores=existing_scores)

@bp.route('/score/batch/class', methods=['GET', 'POST'])
@login_required
@teacher_required
def score_batch_by_class():
    classes = Class.query().all()
    subjects = Subject.query().all()
    
    if request.method == 'POST':
        class_id = request.form.get('class_id', type=int)
        subject_id = request.form.get('subject_id', type=int)
        exam_date_str = request.form.get('exam_date')
        
        if not all([class_id, subject_id, exam_date_str]):
            flash('请填写完整信息', 'error')
            return redirect(url_for('dashboard.score_batch_by_class'))
        
        students = Student.query().filter_by(class_id=class_id).all()
        from app.data_store import ScoreModel
        
        for student in students:
            score_str = request.form.get(f'score_{student.id}')
            if score_str:
                try:
                    score_value = float(score_str)
                    subject = Subject.query().get(subject_id)
                    if subject and 0 <= score_value <= subject.full_score:
                        existing = ScoreModel.find_one(
                            student_id=student.id,
                            subject_id=subject_id,
                            exam_date=exam_date_str
                        )
                        if existing:
                            ScoreModel.update(existing['id'], {'score': score_value})
                        else:
                            ScoreModel.create({
                                'student_id': student.id,
                                'subject_id': subject_id,
                                'score': score_value,
                                'exam_date': exam_date_str,
                                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                            })
                except ValueError:
                    pass
        
        flash('批量成绩保存成功', 'success')
        return redirect(url_for('dashboard.score_batch_by_class'))
    
    class_id = request.args.get('class_id', type=int)
    subject_id = request.args.get('subject_id', type=int)
    exam_date = request.args.get('exam_date')
    
    students = []
    existing_scores = {}
    if class_id and subject_id and exam_date:
        students = Student.query().filter_by(class_id=class_id).all()
        from app.data_store import ScoreModel
        scores = ScoreModel.filter_by(subject_id=subject_id, exam_date=exam_date)
        for s in scores:
            existing_scores[s['student_id']] = s['score']
    
    return render_template('dashboard/score_batch_by_class.html',
                         classes=classes,
                         subjects=subjects,
                         students=students,
                         existing_scores=existing_scores,
                         selected_class=class_id,
                         selected_subject=subject_id,
                         selected_exam_date=exam_date)

@bp.route('/statistics')
@login_required
@teacher_required
def statistics():
    classes = Class.query().all()
    subjects = Subject.query().all()
    
    class_id = request.args.get('class_id', type=int)
    exam_date = request.args.get('exam_date')
    
    from app.data_store import ScoreModel, StudentModel, SubjectModel, ClassModel
    all_scores = ScoreModel.all()
    exam_dates = sorted(list(set(s['exam_date'] for s in all_scores if s['exam_date'])), reverse=True)
    
    statistics_data = None
    rankings = None
    
    if class_id and exam_date:
        class_info = ClassModel.get_by_id(class_id)
        students = StudentModel.filter_by(class_id=class_id)
        subjects_list = SubjectModel.all()
        
        subject_stats = {}
        student_scores = {}
        
        for subj in subjects_list:
            scores_for_subj = []
            for student in students:
                score = ScoreModel.find_one(
                    student_id=student['id'],
                    subject_id=subj['id'],
                    exam_date=exam_date
                )
                if score:
                    scores_for_subj.append(score['score'])
                    if student['id'] not in student_scores:
                        student_scores[student['id']] = {}
                    student_scores[student['id']][subj['id']] = score['score']
            
            if scores_for_subj:
                subject_stats[subj['id']] = {
                    'subject': subj,
                    'average': round(sum(scores_for_subj) / len(scores_for_subj), 1),
                    'max': max(scores_for_subj),
                    'min': min(scores_for_subj),
                    'count': len(scores_for_subj),
                    'distribution': get_score_distribution(scores_for_subj, subj['full_score'])
                }
        
        student_rankings = []
        for student in students:
            scores_dict = student_scores.get(student['id'], {})
            total_score = sum(scores_dict.values())
            avg_score = total_score / len(scores_dict) if scores_dict else 0
            
            subject_ranks = {}
            for subj in subjects_list:
                if subj['id'] in scores_dict:
                    subj_scores = []
                    for s in students:
                        s_score = ScoreModel.find_one(
                            student_id=s['id'],
                            subject_id=subj['id'],
                            exam_date=exam_date
                        )
                        if s_score:
                            subj_scores.append((s['id'], s_score['score']))
                    
                    subj_scores.sort(key=lambda x: x[1], reverse=True)
                    for rank, (s_id, score) in enumerate(subj_scores, 1):
                        if s_id == student['id']:
                            subject_ranks[subj['id']] = rank
                            break
            
            student_rankings.append({
                'student': student,
                'scores': scores_dict,
                'total': total_score,
                'average': round(avg_score, 1),
                'subject_ranks': subject_ranks
            })
        
        student_rankings.sort(key=lambda x: x['total'], reverse=True)
        for i, sr in enumerate(student_rankings):
            sr['total_rank'] = i + 1
        
        statistics_data = {
            'class_info': class_info,
            'subject_stats': subject_stats,
            'subjects_list': subjects_list
        }
        rankings = student_rankings
    
    return render_template('dashboard/statistics.html',
                         classes=classes,
                         exam_dates=exam_dates,
                         selected_class=class_id,
                         selected_exam_date=exam_date,
                         statistics_data=statistics_data,
                         rankings=rankings)

def get_score_distribution(scores, full_score):
    intervals = 10
    interval_size = full_score / intervals
    
    distribution = [0] * intervals
    for score in scores:
        if score >= full_score:
            distribution[-1] += 1
        else:
            idx = int(score // interval_size)
            if idx < intervals:
                distribution[idx] += 1
    
    labels = []
    for i in range(intervals):
        start = int(i * interval_size)
        end = int((i + 1) * interval_size)
        if i == intervals - 1:
            labels.append(f'{start}-{int(full_score)}')
        else:
            labels.append(f'{start}-{end}')
    
    return {'labels': labels, 'counts': distribution}

@bp.route('/warning')
@login_required
@teacher_required
def warning():
    classes = Class.query().all()
    subjects = Subject.query().all()
    
    class_id = request.args.get('class_id', type=int)
    subject_id = request.args.get('subject_id', type=int)
    exam_date = request.args.get('exam_date')
    
    from app.data_store import ScoreModel, StudentModel, SubjectModel, ClassModel, SettingsModel
    all_scores = ScoreModel.all()
    exam_dates = sorted(list(set(s['exam_date'] for s in all_scores if s['exam_date'])), reverse=True)
    
    failing_students = None
    pass_scores = {}
    
    for subj in subjects:
        pass_score = SettingsModel.get_setting(f'pass_score_{subj.code}')
        if pass_score is None:
            pass_score = int(subj.full_score * 0.6)
        else:
            pass_score = int(pass_score)
        pass_scores[subj.id] = pass_score
    
    if class_id and exam_date:
        class_info = ClassModel.get_by_id(class_id)
        students = StudentModel.filter_by(class_id=class_id)
        
        failing_students = []
        for student in students:
            student_failures = []
            for subj in subjects:
                if subject_id and subj.id != subject_id:
                    continue
                
                score = ScoreModel.find_one(
                    student_id=student['id'],
                    subject_id=subj['id'],
                    exam_date=exam_date
                )
                
                if score:
                    pass_score = pass_scores.get(subj.id, 60)
                    if score['score'] < pass_score:
                        student_failures.append({
                            'subject': subj,
                            'score': score['score'],
                            'pass_score': pass_score
                        })
            
            if student_failures:
                class_of_student = ClassModel.get_by_id(student['class_id'])
                failing_students.append({
                    'student': student,
                    'class': class_of_student,
                    'failures': student_failures,
                    'failure_count': len(student_failures)
                })
        
        failing_students.sort(key=lambda x: x['failure_count'], reverse=True)
    
    return render_template('dashboard/warning.html',
                         classes=classes,
                         subjects=subjects,
                         exam_dates=exam_dates,
                         selected_class=class_id,
                         selected_subject=subject_id,
                         selected_exam_date=exam_date,
                         failing_students=failing_students,
                         pass_scores=pass_scores)

@bp.route('/warning/settings', methods=['GET', 'POST'])
@login_required
@teacher_required
def warning_settings():
    subjects = Subject.query().all()
    
    if request.method == 'POST':
        for subj in subjects:
            pass_score = request.form.get(f'pass_score_{subj.id}')
            if pass_score:
                try:
                    pass_score = int(pass_score)
                    if 0 <= pass_score <= subj.full_score:
                        SettingsModel.set_setting(f'pass_score_{subj.code}', pass_score)
                except ValueError:
                    pass
        
        flash('及格线设置已保存', 'success')
        return redirect(url_for('dashboard.warning_settings'))
    
    pass_scores = {}
    for subj in subjects:
        pass_score = SettingsModel.get_setting(f'pass_score_{subj.code}')
        if pass_score is None:
            pass_score = int(subj.full_score * 0.6)
        else:
            pass_score = int(pass_score)
        pass_scores[subj.id] = pass_score
    
    return render_template('dashboard/warning_settings.html',
                         subjects=subjects,
                         pass_scores=pass_scores)

@bp.route('/search')
@login_required
@teacher_required
def search_student():
    query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    
    results = []
    
    if query:
        from app.data_store import StudentModel, ScoreModel, SubjectModel, ClassModel, SettingsModel
        all_students = StudentModel.all()
        
        matched_students = []
        for student in all_students:
            if query.lower() in student['name'].lower() or query in student['student_id']:
                matched_students.append(student)
        
        if matched_students:
            subjects = SubjectModel.all()
            all_scores = ScoreModel.all()
            exam_dates = sorted(list(set(s['exam_date'] for s in all_scores if s['exam_date'])), reverse=True)
            
            selected_exam_date = request.args.get('exam_date', exam_dates[0] if exam_dates else None)
            
            for student in matched_students:
                class_info = ClassModel.get_by_id(student['class_id'])
                
                student_scores = {}
                total_score = 0
                score_count = 0
                
                for subj in subjects:
                    score = ScoreModel.find_one(
                        student_id=student['id'],
                        subject_id=subj['id'],
                        exam_date=selected_exam_date
                    )
                    if score:
                        student_scores[subj['id']] = score['score']
                        total_score += score['score']
                        score_count += 1
                
                class_students = StudentModel.filter_by(class_id=student['class_id'])
                class_scores = []
                for cs in class_students:
                    cs_total = 0
                    cs_count = 0
                    for subj in subjects:
                        s = ScoreModel.find_one(
                            student_id=cs['id'],
                            subject_id=subj['id'],
                            exam_date=selected_exam_date
                        )
                        if s:
                            cs_total += s['score']
                            cs_count += 1
                    if cs_count > 0:
                        class_scores.append((cs['id'], cs_total))
                
                class_scores.sort(key=lambda x: x[1], reverse=True)
                total_rank = None
                for rank, (s_id, score) in enumerate(class_scores, 1):
                    if s_id == student['id']:
                        total_rank = rank
                        break
                
                results.append({
                    'student': student,
                    'class': class_info,
                    'scores': student_scores,
                    'total': total_score,
                    'average': round(total_score / score_count, 1) if score_count > 0 else 0,
                    'total_rank': total_rank,
                    'class_size': len(class_students)
                })
    
    per_page = 10
    total = len(results)
    start = (page - 1) * per_page
    end = start + per_page
    
    class Pagination:
        def __init__(self, items, total, page, per_page):
            self.items = items
            self.total = total
            self.page = page
            self.per_page = per_page
            self.pages = (total + per_page - 1) // per_page if per_page > 0 else 0
            self.has_prev = page > 1
            self.has_next = page < self.pages
            self.prev_num = page - 1 if self.has_prev else None
            self.next_num = page + 1 if self.has_next else None
    
    pagination = Pagination(results[start:end], total, page, per_page)
    
    from app.data_store import ScoreModel
    all_scores = ScoreModel.all()
    exam_dates = sorted(list(set(s['exam_date'] for s in all_scores if s['exam_date'])), reverse=True)
    selected_exam_date = request.args.get('exam_date', exam_dates[0] if exam_dates else None)
    
    from app.data_store import SubjectModel
    subjects = SubjectModel.all()
    
    return render_template('dashboard/search.html',
                         query=query,
                         pagination=pagination,
                         subjects=subjects,
                         exam_dates=exam_dates,
                         selected_exam_date=selected_exam_date)
