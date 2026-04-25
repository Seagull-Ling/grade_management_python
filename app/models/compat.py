from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from typing import List, Optional, Dict, Any
from app.data_store import UserModel, ClassModel, StudentModel, SubjectModel, ScoreModel

class QueryProxy:
    def __init__(self, model_class, data_model, filters=None):
        self.model_class = model_class
        self.data_model = data_model
        self.filters = filters or {}
        self._order_by = None
        self._paginated = False
    
    def __call__(self):
        return self
    
    def filter_by(self, **kwargs):
        new_filters = {**self.filters, **kwargs}
        return QueryProxy(self.model_class, self.data_model, new_filters)
    
    def order_by(self, *args):
        self._order_by = args
        return self
    
    def all(self):
        items = self.data_model.filter_by(**self.filters) if self.filters else self.data_model.all()
        return [self.model_class._wrap(item) for item in items]
    
    def first(self):
        items = self.all()
        return items[0] if items else None
    
    def get(self, id):
        item = self.data_model.get_by_id(id)
        return self.model_class._wrap(item) if item else None
    
    def get_or_404(self, id):
        item = self.get(id)
        if item is None:
            from flask import abort
            abort(404)
        return item
    
    def count(self):
        return len(self.all())
    
    def paginate(self, page=1, per_page=10, error_out=False):
        items = self.all()
        if self._order_by:
            for order in self._order_by:
                if hasattr(order, 'desc') and callable(order.desc):
                    attr_name = order.__self__.__name__ if hasattr(order, '__self__') else str(order).split('.')[-1]
                    if 'desc' in str(order):
                        items.sort(key=lambda x: getattr(x, attr_name, None) or '', reverse=True)
                    else:
                        items.sort(key=lambda x: getattr(x, attr_name, None) or '')
        
        total = len(items)
        start = (page - 1) * per_page
        end = start + per_page
        page_items = items[start:end]
        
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
            
            def iter_pages(self, left_edge=2, left_current=2, right_current=3, right_edge=2):
                pages = []
                for p in range(1, self.pages + 1):
                    if p <= left_edge or p > self.pages - right_edge:
                        pages.append(p)
                    elif self.page - left_current <= p <= self.page + right_current:
                        pages.append(p)
                    elif pages and pages[-1] is not None:
                        pages.append(None)
                    elif pages and pages[-1] is None:
                        continue
                return pages
        
        return Pagination(page_items, total, page, per_page)

class QueryDescriptor:
    def __get__(self, instance, owner):
        data_model_map = {
            'User': UserModel,
            'Class': ClassModel,
            'Student': StudentModel,
            'Subject': SubjectModel,
            'Score': ScoreModel,
        }
        data_model = data_model_map.get(owner.__name__)
        return QueryProxy(owner, data_model)

class AttrDescriptor:
    def __init__(self, name):
        self.name = name
    
    def __get__(self, instance, owner):
        class Column:
            def __init__(self, name):
                self.__name__ = name
            def asc(self):
                return self
            def desc(self):
                return self
        return Column(self.name)

class User:
    query = QueryDescriptor()
    id = AttrDescriptor('id')
    
    def __init__(self, **kwargs):
        self.id = kwargs.get('id')
        self.username = kwargs.get('username')
        self.email = kwargs.get('email')
        self.password_hash = kwargs.get('password_hash')
        self.role = kwargs.get('role', 'teacher')
        self._data = kwargs
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_authenticated(self):
        return True
    
    def is_active(self):
        return True
    
    def is_anonymous(self):
        return False
    
    def get_id(self):
        return str(self.id)
    
    @classmethod
    def _wrap(cls, data: Dict[str, Any]) -> 'User':
        return cls(**data)

class Class:
    query = QueryDescriptor()
    id = AttrDescriptor('id')
    
    def __init__(self, **kwargs):
        self.id = kwargs.get('id')
        self.name = kwargs.get('name')
        self.grade = kwargs.get('grade')
        self.created_at = kwargs.get('created_at')
        if isinstance(self.created_at, str):
            try:
                self.created_at = datetime.strptime(self.created_at, '%Y-%m-%d %H:%M:%S')
            except:
                pass
        self._data = kwargs
    
    @classmethod
    def _wrap(cls, data: Dict[str, Any]) -> 'Class':
        return cls(**data)
    
    @property
    def students(self):
        return Student.query.filter_by(class_id=self.id)

class Student:
    query = QueryDescriptor()
    id = AttrDescriptor('id')
    
    def __init__(self, **kwargs):
        self.id = kwargs.get('id')
        self.student_id = kwargs.get('student_id')
        self.name = kwargs.get('name')
        self.gender = kwargs.get('gender')
        self.date_of_birth = kwargs.get('date_of_birth')
        if isinstance(self.date_of_birth, str):
            try:
                self.date_of_birth = datetime.strptime(self.date_of_birth, '%Y-%m-%d').date()
            except:
                pass
        self.class_id = kwargs.get('class_id')
        self.created_at = kwargs.get('created_at')
        if isinstance(self.created_at, str):
            try:
                self.created_at = datetime.strptime(self.created_at, '%Y-%m-%d %H:%M:%S')
            except:
                pass
        self._data = kwargs
    
    @classmethod
    def _wrap(cls, data: Dict[str, Any]) -> 'Student':
        return cls(**data)
    
    @property
    def class_(self):
        return Class.query.get(self.class_id)
    
    @property
    def scores(self):
        return Score.query.filter_by(student_id=self.id)

class Subject:
    query = QueryDescriptor()
    id = AttrDescriptor('id')
    
    def __init__(self, **kwargs):
        self.id = kwargs.get('id')
        self.name = kwargs.get('name')
        self.code = kwargs.get('code')
        self.full_score = kwargs.get('full_score', 100)
        self._data = kwargs
    
    @classmethod
    def _wrap(cls, data: Dict[str, Any]) -> 'Subject':
        return cls(**data)
    
    @property
    def scores(self):
        return Score.query.filter_by(subject_id=self.id)

class Score:
    query = QueryDescriptor()
    id = AttrDescriptor('id')
    
    def __init__(self, **kwargs):
        self.id = kwargs.get('id')
        self.student_id = kwargs.get('student_id')
        self.subject_id = kwargs.get('subject_id')
        self.score = kwargs.get('score')
        self.exam_date = kwargs.get('exam_date')
        if isinstance(self.exam_date, str):
            try:
                self.exam_date = datetime.strptime(self.exam_date, '%Y-%m-%d').date()
            except:
                pass
        self.created_at = kwargs.get('created_at')
        if isinstance(self.created_at, str):
            try:
                self.created_at = datetime.strptime(self.created_at, '%Y-%m-%d %H:%M:%S')
            except:
                pass
        self._data = kwargs
    
    @classmethod
    def _wrap(cls, data: Dict[str, Any]) -> 'Score':
        return cls(**data)
    
    @property
    def student(self):
        return Student.query.get(self.student_id)
    
    @property
    def subject(self):
        return Subject.query.get(self.subject_id)

class db_session:
    @property
    def session(self):
        return self
    
    @staticmethod
    def add(instance):
        model_map = {
            'User': UserModel,
            'Class': ClassModel,
            'Student': StudentModel,
            'Subject': SubjectModel,
            'Score': ScoreModel,
        }
        class_name = instance.__class__.__name__
        model = model_map.get(class_name)
        if model:
            data = instance._data.copy() if hasattr(instance, '_data') else {}
            if 'id' in data and data['id'] is None:
                del data['id']
            if hasattr(instance, 'password_hash') and 'password' in data:
                instance.set_password(data['password'])
                data['password_hash'] = instance.password_hash
                del data['password']
            for key in ['id', 'created_at']:
                if key in data and data[key] is None:
                    del data[key]
            from datetime import datetime
            if class_name not in ['User', 'Subject'] and 'created_at' not in data:
                data['created_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if class_name == 'Student' and 'date_of_birth' in data:
                if isinstance(data['date_of_birth'], datetime):
                    data['date_of_birth'] = data['date_of_birth'].strftime('%Y-%m-%d')
            if class_name == 'Score' and 'exam_date' in data:
                if isinstance(data['exam_date'], datetime):
                    data['exam_date'] = data['exam_date'].strftime('%Y-%m-%d')
            result = model.create(data)
            instance.id = result.get('id')
            if hasattr(instance, '_data'):
                instance._data = result
    
    @staticmethod
    def delete(instance):
        model_map = {
            'User': UserModel,
            'Class': ClassModel,
            'Student': StudentModel,
            'Subject': SubjectModel,
            'Score': ScoreModel,
        }
        class_name = instance.__class__.__name__
        model = model_map.get(class_name)
        if model and instance.id:
            model.delete(instance.id)
    
    @staticmethod
    def commit():
        pass
    
    @staticmethod
    def rollback():
        pass
    
    @staticmethod
    def query(entity):
        return entity.query

db = db_session()
