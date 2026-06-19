import os
import django
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright
import time
import subprocess

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'adminpass')

from onlinecourse.models import Course, Lesson, Enrollment, Question, Choice, Instructor, Learner

# Create dummy data
user = User.objects.first()
course, _ = Course.objects.get_or_create(name='Cloud Application Development with Database', description='Learn cloud dev')
enrollment, _ = Enrollment.objects.get_or_create(user=user, course=course)

lesson1, _ = Lesson.objects.get_or_create(title='Introduction to Django', order=1, course=course, content='Django intro content')

q1, _ = Question.objects.get_or_create(lesson=lesson1, question_text='What is Django?', grade=10)
c1_1, _ = Choice.objects.get_or_create(question=q1, choice_text='A web framework', is_correct=True)
c1_2, _ = Choice.objects.get_or_create(question=q1, choice_text='A database', is_correct=False)

q2, _ = Question.objects.get_or_create(lesson=lesson1, question_text='Which pattern does Django follow?', grade=10)
c2_1, _ = Choice.objects.get_or_create(question=q2, choice_text='MVC', is_correct=False)
c2_2, _ = Choice.objects.get_or_create(question=q2, choice_text='MVT', is_correct=True)

print("Database seeded successfully.")

def take_screenshots():
    # Start server
    server = subprocess.Popen(["python", "manage.py", "runserver", "8000"])
    time.sleep(3) # wait for server to start
    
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
        # To get the exam result, we need to submit the form or just hit the submit url
        # We can simulate the exam submission
        # Let's hit the submit URL directly using a POST request via playwright
        # Wait, the views.submit view expects logged in user.
        # We are logged in as admin. So we can just go to the exam page?
        # We don't have the course detail page rendered, we only have dummy views.
        # But we can just POST to submit
        page.request.post(f"http://localhost:8000/onlinecourse/{course.id}/submit/", data={
            f"choice_{c1_1.id}": str(c1_1.id),
            f"choice_{c2_2.id}": str(c2_2.id),
        })
        
        # The submit redirects to the result page. Let's just navigate to it directly?
        # Wait, submit creates a Submission object.
        from onlinecourse.models import Submission
        submission = Submission.objects.last()
        if submission:
            page.goto(f"http://localhost:8000/onlinecourse/{course.id}/submission/{submission.id}/result/")
            time.sleep(1)
            page.screenshot(path='07-final.png')
            print("Exam result screenshot taken.")
        else:
            print("Submission failed!")
            
        browser.close()
        
    server.terminate()

if __name__ == '__main__':
    take_screenshots()
