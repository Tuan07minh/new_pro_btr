# app/models/user.py - CHỈ GIỮ User và Role
from app import db, login
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class Role(db.Model):
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.String(255))
    
    # Relationships
    users = db.relationship('User', backref='role_obj', lazy='dynamic')
    
    def __repr__(self):
        return f'<Role {self.name}>'

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    first_name = db.Column(db.String(64), nullable=False)
    last_name = db.Column(db.String(64), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False, default=1)
    avatar = db.Column(db.String(200), default='default_avatar.png')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships - CHỈ reference, không define model
    created_courses = db.relationship('Course', backref='teacher', lazy='dynamic')
    enrollments = db.relationship('Enrollment', backref='student', lazy='dynamic')
    submissions = db.relationship('Submission', backref='student', lazy='dynamic')
    progress_records = db.relationship('Progress', backref='student', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @property
    def is_teacher(self):
        return self.role_obj and self.role_obj.name == 'teacher'
    
    @property
    def is_student(self):
        return self.role_obj and self.role_obj.name == 'student'
    
    @property
    def is_admin(self):
        return self.role_obj and self.role_obj.name == 'admin'
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def update_last_seen(self):
        self.last_seen = datetime.utcnow()
        db.session.commit()
    
    def get_enrolled_courses(self):
        # Import locally để tránh circular import
        from app.models.course import Enrollment
        return [enrollment.course for enrollment in self.enrollments if enrollment.is_active]
    
    def is_enrolled_in(self, course):
        return self.enrollments.filter_by(course_id=course.id, is_active=True).first() is not None
    
    def __repr__(self):
        return f'<User {self.username}>'

@login.user_loader
def load_user(id):
    return User.query.get(int(id))

# Helper functions
def create_default_roles():
    roles = [
        {'name': 'student', 'description': 'Học sinh'},
        {'name': 'teacher', 'description': 'Giáo viên'},
        {'name': 'admin', 'description': 'Quản trị viên'}
    ]
    
    for role_data in roles:
        role = Role.query.filter_by(name=role_data['name']).first()
        if not role:
            role = Role(name=role_data['name'], description=role_data['description'])
            db.session.add(role)
    
    try:
        db.session.commit()
        print("✅ Đã tạo các role mặc định")
    except Exception as e:
        db.session.rollback()
        print(f"❌ Lỗi tạo role: {e}")

def create_default_admin():
    admin_role = Role.query.filter_by(name='admin').first()
    if not admin_role:
        return
    
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@learning.com',
            first_name='Admin',
            last_name='System',
            role_id=admin_role.id
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        try:
            db.session.commit()
            print("✅ Đã tạo tài khoản admin mặc định")
            print("   Username: admin")
            print("   Password: admin123")
        except Exception as e:
            db.session.rollback()
            print(f"❌ Lỗi tạo admin: {e}")