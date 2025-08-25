from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import current_user, login_user, logout_user, login_required
from sqlalchemy import func
from datetime import datetime, timedelta
from app import db
from app.models.user import User, Role  # Chỉ import User và Role từ user.py
from app.models.course import Course, Lesson, Enrollment  # Import từ course.py

bp = Blueprint('main', __name__)

@bp.route('/')
@bp.route('/index')
def index():
    return render_template('index.html')

@bp.route('/courses')
def courses():
    try:
        # Sửa filter để phù hợp với Course model
        courses = Course.query.filter_by(is_published=True).all()
        return render_template('courses/index.html', courses=courses)
    except Exception as e:
        flash(f'Lỗi tải khóa học: {str(e)}', 'error')
        return render_template('courses/index.html', courses=[])

@bp.route('/dashboard/student')
@login_required
def student_dashboard():
    if not current_user.is_student:
        flash('Bạn không có quyền truy cập trang này.', 'error')
        return redirect(url_for('main.index'))
    
    # Lấy các khóa học đã đăng ký
    enrolled_courses = current_user.get_enrolled_courses()
    
    # Tính toán stats cho dashboard
    stats = {
        'total_courses': len(enrolled_courses),
        'avg_progress': 0,
        'total_assignments': 0,
        'avg_score': 0,
        'completed_courses': 0
    }
    
    # Tính tiến độ và stats chi tiết
    courses_with_progress = []
    total_progress = 0
    total_assignments = 0
    total_score = 0
    score_count = 0
    
    for course in enrolled_courses:
        # Tính tiến độ khóa học (giả sử dựa trên số bài học hoàn thành)
        total_lessons = course.lessons.count() if course.lessons else 0
        completed_lessons = 0  # Cần implement logic hoàn thành bài học
        
        if total_lessons > 0:
            progress = int((completed_lessons / total_lessons) * 100)
        else:
            progress = 0
            
        # Lấy thông tin giáo viên
        teacher_name = course.teacher.full_name if course.teacher else "Chưa có"
        
        # Tính số bài tập (giả sử mỗi lesson có 1-2 bài tập)
        assignments = total_lessons * 1.5 if total_lessons > 0 else 0
        total_assignments += assignments
        
        # Điểm số giả (sẽ lấy từ quiz results sau)
        score = 75 + (progress * 0.25)  # Điểm tăng theo tiến độ
        if progress > 0:
            total_score += score
            score_count += 1
        
        courses_with_progress.append({
            'course': course,
            'progress': progress,
            'teacher_name': teacher_name,
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'assignments': int(assignments),
            'score': round(score, 1)
        })
        
        total_progress += progress
        
        if progress >= 100:
            stats['completed_courses'] += 1
    
    # Tính trung bình
    if len(enrolled_courses) > 0:
        stats['avg_progress'] = int(total_progress / len(enrolled_courses))
        stats['total_assignments'] = int(total_assignments)
        
    if score_count > 0:
        stats['avg_score'] = round(total_score / score_count, 1)
    
    # Tạo thông báo mẫu
    notifications = [
        {
            'type': 'assignment',
            'title': 'Bài tập mới',
            'message': 'Toán học - Hạn nộp: 26/08',
            'time': '2 giờ trước',
            'icon': 'fas fa-exclamation-circle',
            'color': 'danger'
        },
        {
            'type': 'grade',
            'title': 'Điểm mới',
            'message': 'Vật lý - Bài kiểm tra: 8.5/10',
            'time': '1 ngày trước',
            'icon': 'fas fa-check-circle',
            'color': 'success'
        },
        {
            'type': 'course',
            'title': 'Bài học mới',
            'message': 'Hóa học - Chương 3 đã cập nhật',
            'time': '2 ngày trước',
            'icon': 'fas fa-info-circle',
            'color': 'info'
        }
    ]
    
    # Data cho biểu đồ tiến độ (dữ liệu mẫu theo ngày trong tuần)
    progress_chart_data = {
        'labels': ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'],
        'data': [65, 70, 75, 80, 78, 85, 88]  # Tiến độ học tập theo ngày
    }
    
    # Hoạt động gần đây
    recent_activities = [
        {
            'type': 'completed_lesson',
            'title': 'Hoàn thành bài học',
            'course': 'Toán học cơ bản',
            'lesson': 'Bài 15: Phương trình bậc 2',
            'time': '30 phút trước',
            'icon': 'fas fa-check-circle',
            'color': 'success'
        },
        {
            'type': 'quiz_completed',
            'title': 'Làm bài kiểm tra',
            'course': 'Vật lý 12',
            'lesson': 'Kiểm tra chương 2',
            'score': '8.5/10',
            'time': '2 giờ trước',
            'icon': 'fas fa-trophy',
            'color': 'warning'
        }
    ]
    
    return render_template('dashboard/student.html', 
                         courses=courses_with_progress,
                         stats=stats,
                         notifications=notifications,
                         progress_chart_data=progress_chart_data,
                         recent_activities=recent_activities)

@bp.route('/dashboard/teacher')
@login_required
def teacher_dashboard():
    if not current_user.is_teacher:
        flash('Bạn không có quyền truy cập trang này.', 'error')
        return redirect(url_for('main.index'))
    
    # Lấy các khóa học do giáo viên tạo
    my_courses = current_user.created_courses.all()
    
    # Tính stats cho giáo viên
    stats = {
        'total_courses': len(my_courses),
        'total_students': 0,
        'total_lessons': 0,
        'avg_rating': 0
    }
    
    # Tính chi tiết cho từng khóa học
    courses_with_stats = []
    total_students = 0
    total_lessons = 0
    
    for course in my_courses:
        # Đếm số học sinh đăng ký
        student_count = course.enrollments.count() if hasattr(course, 'enrollments') else 0
        total_students += student_count
        
        # Đếm số bài học
        lesson_count = course.lessons.count() if hasattr(course, 'lessons') else 0
        total_lessons += lesson_count
        
        # Tính rating giả (4.0-5.0)
        rating = 4.2 + (student_count * 0.01) if student_count > 0 else 4.0
        
        courses_with_stats.append({
            'course': course,
            'student_count': student_count,
            'lesson_count': lesson_count,
            'rating': round(min(rating, 5.0), 1)
        })
    
    stats['total_students'] = total_students
    stats['total_lessons'] = total_lessons
    stats['avg_rating'] = 4.5  # Rating trung bình giả
    
    return render_template('dashboard/teacher.html', 
                         courses=courses_with_stats,
                         stats=stats)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        # Chuyển hướng dựa trên role
        if current_user.is_student:
            return redirect(url_for('main.student_dashboard'))
        elif current_user.is_teacher:
            return redirect(url_for('main.teacher_dashboard'))
        else:
            return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        remember_me = request.form.get('remember_me', False)
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password) and user.is_active:
            login_user(user, remember=remember_me)
            user.update_last_seen()  # Cập nhật thời gian truy cập
            
            # Chuyển hướng về trang được yêu cầu hoặc dashboard
            next_page = request.args.get('next')
            if not next_page:
                if user.is_student:
                    next_page = url_for('main.student_dashboard')
                elif user.is_teacher:
                    next_page = url_for('main.teacher_dashboard')
                else:
                    next_page = url_for('main.index')
            
            flash(f'Chào mừng {user.full_name}!', 'success')
            return redirect(next_page)
        else:
            flash('Tên đăng nhập hoặc mật khẩu không đúng', 'error')
    
    return render_template('auth/login.html')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        password2 = request.form['password2']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        role_name = request.form.get('role', 'student')  # Mặc định là student
        
        # Kiểm tra validation
        if password != password2:
            flash('Mật khẩu xác nhận không khớp', 'error')
            return render_template('auth/register.html')
        
        if User.query.filter_by(username=username).first():
            flash('Tên đăng nhập đã tồn tại', 'error')
            return render_template('auth/register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email đã được sử dụng', 'error')
            return render_template('auth/register.html')
        
        # Tạo user mới
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            role = Role.query.filter_by(name='student').first()  # Fallback to student
        
        user = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            role_id=role.id
        )
        user.set_password(password)
        
        db.session.add(user)
        try:
            db.session.commit()
            flash('Đăng ký thành công! Vui lòng đăng nhập.', 'success')
            return redirect(url_for('main.login'))
        except Exception as e:
            db.session.rollback()
            flash('Có lỗi xảy ra khi đăng ký. Vui lòng thử lại.', 'error')
    
    # Lấy danh sách role để hiển thị trong form
    roles = Role.query.filter(Role.name.in_(['student', 'teacher'])).all()
    return render_template('auth/register.html', roles=roles)

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Đã đăng xuất thành công.', 'info')
    return redirect(url_for('main.index'))

@bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@bp.route('/course/<int:course_id>')
def course_detail(course_id):
    course = Course.query.get_or_404(course_id)
    
    # Kiểm tra xem user đã đăng ký khóa học chưa
    is_enrolled = False
    if current_user.is_authenticated:
        is_enrolled = current_user.is_enrolled_in(course)
    
    return render_template('courses/detail.html', course=course, is_enrolled=is_enrolled)

@bp.route('/enroll/<int:course_id>', methods=['POST'])
@login_required
def enroll_course(course_id):
    if not current_user.is_student:
        flash('Chỉ học sinh mới có thể đăng ký khóa học.', 'error')
        return redirect(url_for('main.course_detail', course_id=course_id))
    
    course = Course.query.get_or_404(course_id)
    
    if current_user.is_enrolled_in(course):
        flash('Bạn đã đăng ký khóa học này rồi.', 'warning')
        return redirect(url_for('main.course_detail', course_id=course_id))
    
    # Sửa enrollment - dùng student_id thay vì user_id
    enrollment = Enrollment(student_id=current_user.id, course_id=course.id)
    db.session.add(enrollment)
    
    try:
        db.session.commit()
        flash(f'Đã đăng ký thành công khóa học "{course.title}"!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Có lỗi xảy ra khi đăng ký khóa học.', 'error')
    
    return redirect(url_for('main.course_detail', course_id=course_id))