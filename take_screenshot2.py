import os
import django
import subprocess
import time
from playwright.sync_api import sync_playwright

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from django.contrib.auth import get_user_model
from onlinecourse.models import Course, Lesson, Enrollment, Question, Choice, Instructor, Learner, Submission

User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'adminpass')

user = User.objects.first()
course, _ = Course.objects.get_or_create(name='Cloud Application Development with Database', description='Learn cloud dev')
enrollment, _ = Enrollment.objects.get_or_create(user=user, course=course)

lesson1, _ = Lesson.objects.get_or_create(title='Introduction to Django', order=1, course=course, content='Django intro content')

q1, _ = Question.objects.get_or_create(course=course, question_text='What is Django?', grade=10)
c1_1, _ = Choice.objects.get_or_create(question=q1, choice_text='A web framework', is_correct=True)
c1_2, _ = Choice.objects.get_or_create(question=q1, choice_text='A database', is_correct=False)

q2, _ = Question.objects.get_or_create(course=course, question_text='Which pattern does Django follow?', grade=10)
c2_1, _ = Choice.objects.get_or_create(question=q2, choice_text='MVC', is_correct=False)
c2_2, _ = Choice.objects.get_or_create(question=q2, choice_text='MVT', is_correct=True)

# Create a dummy submission
submission = Submission.objects.create(enrollment=enrollment)
submission.choices.add(c1_1)
submission.choices.add(c2_2)
submission.save()

submission_id = submission.id
course_id = course.id

print(f"Database seeded successfully. Submission ID: {submission_id}, Course ID: {course_id}")

def take_screenshots():
    server = subprocess.Popen(["python", "manage.py", "runserver", "8000"])
    time.sleep(3)
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            
            # Admin site screenshot
            page.goto('http://localhost:8000/admin/login/?next=/admin/')
            page.fill('input[name="username"]', 'admin')
            page.fill('input[name="password"]', 'adminpass')
            page.click('input[type="submit"]')
            time.sleep(1)
            page.screenshot(path='03-admin-site.png')
            print("Admin screenshot taken.")
            
            # Exam result screenshot
            page.goto(f"http://localhost:8000/onlinecourse/{course_id}/submission/{submission_id}/result/")
            time.sleep(1)
            page.screenshot(path='07-final.png')
            print("Exam result screenshot taken.")
            
            browser.close()
    finally:
        server.terminate()

if __name__ == '__main__':
    take_screenshots()
