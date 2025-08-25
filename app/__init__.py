from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
migrate = Migrate()
login = LoginManager()  # Đặt tên là 'login' để match với user.py

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Khởi tạo extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login.init_app(app)
    
    # Cấu hình Flask-Login
    login.login_view = 'main.login'  # hoặc route login của bạn
    login.login_message = 'Vui lòng đăng nhập để truy cập trang này.'
    login.login_message_category = 'info'
    
    # Import models (sau khi khởi tạo db và login)
    from app.models import user
    
    # Import và đăng ký blueprints
    from app.routes.main import bp as main_bp
    app.register_blueprint(main_bp)
    
    return app

# Import models ở cuối để tránh circular import
from app.models import user