import os
import django
from datetime import timedelta
from django.utils import timezone

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "g7_exam.settings")
django.setup()

from django.contrib.auth.models import User
from exams.models import Exam, Question, Choice

def setup():
    # Create superuser
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin')
        print("Superuser 'admin' created with password 'admin'")

    # Create dummy exam
    if not Exam.objects.filter(title='Python Fundamentals').exists():
        exam = Exam.objects.create(
            title='Python Fundamentals',
            description='Test your basic knowledge of Python programming.',
            start_time=timezone.now() - timedelta(days=1),
            end_time=timezone.now() + timedelta(days=7),
            duration_minutes=5,
            is_active=True
        )

        q1 = Question.objects.create(exam=exam, text='What is the keyword to define a function in Python?', points=10)
        Choice.objects.create(question=q1, text='def', is_correct=True)
        Choice.objects.create(question=q1, text='func', is_correct=False)
        Choice.objects.create(question=q1, text='function', is_correct=False)
        Choice.objects.create(question=q1, text='define', is_correct=False)

        q2 = Question.objects.create(exam=exam, text='Which of the following is a mutable data type?', points=10)
        Choice.objects.create(question=q2, text='Tuple', is_correct=False)
        Choice.objects.create(question=q2, text='String', is_correct=False)
        Choice.objects.create(question=q2, text='List', is_correct=True)
        Choice.objects.create(question=q2, text='Integer', is_correct=False)

        print("Dummy exam 'Python Fundamentals' created.")

if __name__ == '__main__':
    setup()
