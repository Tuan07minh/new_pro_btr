# app/models/__init__.py
from .user import User, Role
from .course import Course, Lesson, Enrollment  
from .quiz import Question, Submission, Progress

__all__ = [
    'User', 'Role',
    'Course', 'Lesson', 'Enrollment',
    'Question', 'Submission', 'Progress'
]