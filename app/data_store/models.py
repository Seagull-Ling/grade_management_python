from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, TypeVar, Generic
from app.data_store.excel_store import read_all, read_by_id, create, update, delete, filter_by, find_one, count, get_next_id

T = TypeVar('T')

class BaseModel(ABC, Generic[T]):
    file_name: str = None
    
    @classmethod
    def all(cls) -> List[Dict[str, Any]]:
        return read_all(cls.file_name)
    
    @classmethod
    def get_by_id(cls, id: int) -> Optional[Dict[str, Any]]:
        return read_by_id(cls.file_name, id)
    
    @classmethod
    def create(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        return create(cls.file_name, data)
    
    @classmethod
    def update(cls, id: int, data: Dict[str, Any]) -> bool:
        return update(cls.file_name, id, data)
    
    @classmethod
    def delete(cls, id: int) -> bool:
        return delete(cls.file_name, id)
    
    @classmethod
    def filter_by(cls, **kwargs) -> List[Dict[str, Any]]:
        return filter_by(cls.file_name, **kwargs)
    
    @classmethod
    def find_one(cls, **kwargs) -> Optional[Dict[str, Any]]:
        return find_one(cls.file_name, **kwargs)
    
    @classmethod
    def count(cls) -> int:
        return count(cls.file_name)
    
    @classmethod
    def get_next_id(cls) -> int:
        return get_next_id(cls.file_name)

class UserModel(BaseModel):
    file_name = 'users'

class ClassModel(BaseModel):
    file_name = 'classes'

class StudentModel(BaseModel):
    file_name = 'students'

class SubjectModel(BaseModel):
    file_name = 'subjects'

class ScoreModel(BaseModel):
    file_name = 'scores'

class SettingsModel(BaseModel):
    file_name = 'settings'
    
    @classmethod
    def get_setting(cls, key: str, default: Any = None) -> Any:
        setting = find_one('settings', key=key)
        return setting.get('value') if setting else default
    
    @classmethod
    def set_setting(cls, key: str, value: Any) -> bool:
        existing = find_one('settings', key=key)
        if existing:
            return update('settings', existing['id'], {'value': str(value)})
        else:
            create('settings', {'key': key, 'value': str(value)})
            return True
