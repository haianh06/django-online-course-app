from django.shortcuts import render
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render, redirect
from .models import Course, Lesson, Enrollment, Submission, Question, Choice
from django.urls import reverse
from django.views import generic
from django.http import Http404

# ... (other view classes/functions if they were in the lab)
def index(request): return HttpResponse("Index")
def login(request): return HttpResponse("Login")
def logout(request): return HttpResponse("Logout")
def registration(request): return HttpResponse("Registration")

def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = Enrollment.objects.get(user=request.user, course=course)
    submission = Submission.objects.create(enrollment=enrollment)
    
    # Process choices
    for question in course.question_set.all():
        for choice in question.choice_set.all():
            choice_id = request.POST.get('choice_' + str(choice.id))
            if choice_id:
                selected_choice = Choice.objects.get(pk=choice_id)
                submission.choices.add(selected_choice)
                
    submission.save()
    return HttpResponseRedirect(reverse('onlinecourse:show_exam_result', args=(course.id, submission.id,)))

def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    
    total_questions = course.question_set.count()
    correct_answers = 0
    
    for question in course.question_set.all():
        student_choices = submission.choices.filter(question=question)
        correct_choices = question.choice_set.filter(is_correct=True)
        
        if set(student_choices) == set(correct_choices):
            correct_answers += 1
            
    score = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
    
    context = {
        'course': course,
        'submission': submission,
        'score': score,
        'total_questions': total_questions,
        'correct_answers': correct_answers
    }
    
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
