from flask import Flask
from config import config

from app.models.compat import db

login_manager = None
csrf = None

def load_user(id):
    from app.models.compat import User
    return User.query.get(int(id))

def create_app(config_name='default'):
    global login_manager, csrf
    
    from flask_login import LoginManager
    from flask_wtf.csrf import CSRFProtect
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.user_loader(load_user)
    
    csrf = CSRFProtect()
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    from app.data_store import ensure_excel_files
    ensure_excel_files()
    
    login_manager.init_app(app)
    csrf.init_app(app)
    
    from .routes import auth, admin, dashboard
    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(dashboard.bp)
    
    return app 
