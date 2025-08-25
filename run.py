# run.py
from app import create_app, db

app = create_app()

@app.shell_context_processor
def make_shell_context():
    from app.models import (User, Role, Course, Lesson, Enrollment,
                           Question, Submission, Progress)
    return {
        'db': db,
        'User': User, 'Role': Role,
        'Course': Course, 'Lesson': Lesson, 'Enrollment': Enrollment,
        'Question': Question, 'Submission': Submission, 'Progress': Progress
    }

def init_database():
    """Khởi tạo database và dữ liệu mặc định"""
    try:
        # Tạo tất cả bảng
        db.create_all()
        print("✅ Đã tạo các bảng database")
        
        # Import functions để tạo dữ liệu mặc định  
        from app.models.user import create_default_roles, create_default_admin
        
        # Tạo roles và admin mặc định
        create_default_roles()
        create_default_admin()
        
        print("✅ Khởi tạo database thành công!")
        
    except Exception as e:
        print(f"❌ Lỗi khởi tạo database: {e}")
        db.session.rollback()

if __name__ == '__main__':
    with app.app_context():
        init_database()
    
    print("🚀 Đang khởi động Flask server...")
    print("📝 Tài khoản admin mặc định:")
    print("   Username: admin")
    print("   Password: admin123")
    print("   URL: http://127.0.0.1:5000")
    
    app.run(debug=True)