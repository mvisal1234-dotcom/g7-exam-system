from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from django.db import connection
from django.db.models import Avg, Count, Max, Min
from .models import Exam, Question, Choice, StudentExam, StudentAnswer
from .forms import RegisterForm, TakeExamForm, ExamForm
from django.contrib import messages

staff_required = user_passes_test(lambda u: u.is_staff, login_url='login')

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    now = timezone.now()
    available_exams = Exam.objects.filter(is_active=True, start_time__lte=now, end_time__gte=now)
    taken_exams = StudentExam.objects.filter(student=request.user)
    taken_exam_ids = taken_exams.values_list('exam_id', flat=True)
    
    context = {
        'available_exams': available_exams.exclude(id__in=taken_exam_ids),
        'taken_exams': taken_exams,
    }
    return render(request, 'exams/dashboard.html', context)

@login_required
def take_exam(request, exam_id):
    exam = get_object_or_404(Exam, pk=exam_id)
    
    # Check if currently available
    if not exam.is_currently_available:
        messages.error(request, "This exam is not currently available.")
        return redirect('dashboard')
        
    # Check if already taken
    if StudentExam.objects.filter(student=request.user, exam=exam).exists():
        messages.error(request, "You have already taken this exam.")
        return redirect('dashboard')
        
    questions = exam.questions.all().prefetch_related('choices')
    
    if request.method == 'POST':
        form = TakeExamForm(request.POST, questions=questions)
        if form.is_valid():
            # Create StudentExam
            student_exam = StudentExam.objects.create(
                student=request.user,
                exam=exam,
                completed_at=timezone.now()
            )
            
            # Create Answers
            for question in questions:
                field_name = f'question_{question.id}'
                choice_id = form.cleaned_data.get(field_name)
                if choice_id:
                    selected_choice = Choice.objects.get(pk=choice_id)
                    StudentAnswer.objects.create(
                        student_exam=student_exam,
                        question=question,
                        selected_choice=selected_choice
                    )
            
            # Attempt to use Postgres stored procedure, fallback to ORM if SQLite
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT calculate_exam_score(%s)", [student_exam.id])
            except Exception:
                # Fallback for SQLite development
                total_score = sum(
                    ans.question.points for ans in student_exam.answers.all() 
                    if ans.selected_choice and ans.selected_choice.is_correct
                )
                student_exam.score = total_score
                student_exam.save()
            
            return redirect('exam_result', student_exam_id=student_exam.id)
    else:
        form = TakeExamForm(questions=questions)
        
    return render(request, 'exams/take_exam.html', {
        'exam': exam,
        'form': form,
    })

@login_required
def exam_result(request, student_exam_id):
    student_exam = get_object_or_404(StudentExam, pk=student_exam_id, student=request.user)
    return render(request, 'exams/result.html', {'student_exam': student_exam})

@staff_required
def teacher_results(request):
    """Teacher view: all exams with student attempt stats."""
    exams = Exam.objects.annotate(
        total_attempts=Count('studentexam'),
        avg_score=Avg('studentexam__score'),
        top_score=Max('studentexam__score'),
        low_score=Min('studentexam__score'),
    ).order_by('-start_time')
    return render(request, 'teacher/results_overview.html', {'exams': exams})

@staff_required
def teacher_exam_detail(request, exam_id):
    """Teacher view: per-student breakdown for a specific exam."""
    exam = get_object_or_404(Exam, pk=exam_id)
    student_exams = StudentExam.objects.filter(exam=exam).select_related('student').order_by('-score')
    total_points = sum(q.points for q in exam.questions.all())
    stats = student_exams.aggregate(
        avg_score=Avg('score'),
        top_score=Max('score'),
        low_score=Min('score'),
    )
    return render(request, 'teacher/exam_detail.html', {
        'exam': exam,
        'student_exams': student_exams,
        'total_points': total_points,
        'stats': stats,
    })

@staff_required
def exam_builder(request, exam_id=None):
    """Single-page exam builder: create or edit an exam with questions+choices."""
    exam = get_object_or_404(Exam, pk=exam_id) if exam_id else None

    if request.method == 'POST':
        form = ExamForm(request.POST, instance=exam)
        if form.is_valid():
            saved_exam = form.save()

            # Delete existing questions if editing (rebuild from scratch)
            if exam_id:
                saved_exam.questions.all().delete()

            # Parse dynamic questions from POST
            q_index = 0
            while f'question_{q_index}_text' in request.POST:
                q_text  = request.POST.get(f'question_{q_index}_text', '').strip()
                q_pts   = request.POST.get(f'question_{q_index}_points', '1')
                if q_text:
                    try:
                        pts = int(q_pts)
                    except ValueError:
                        pts = 1
                    question = Question.objects.create(
                        exam=saved_exam, text=q_text, points=pts
                    )
                    # Parse choices for this question
                    c_index = 0
                    while f'question_{q_index}_choice_{c_index}_text' in request.POST:
                        c_text    = request.POST.get(f'question_{q_index}_choice_{c_index}_text', '').strip()
                        c_correct = request.POST.get(f'question_{q_index}_correct') == str(c_index)
                        if c_text:
                            Choice.objects.create(
                                question=question, text=c_text, is_correct=c_correct
                            )
                        c_index += 1
                q_index += 1

            messages.success(request, f'Exam "{saved_exam.title}" saved successfully!')
            return redirect('exam_builder_edit', exam_id=saved_exam.id)
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = ExamForm(instance=exam)

    # Pass existing questions as JSON for the JS to pre-populate
    existing_questions = []
    if exam:
        for q in exam.questions.prefetch_related('choices').all():
            existing_questions.append({
                'text': q.text,
                'points': q.points,
                'choices': [
                    {'text': c.text, 'is_correct': c.is_correct}
                    for c in q.choices.all()
                ]
            })

    import json
    return render(request, 'teacher/exam_builder.html', {
        'form': form,
        'exam': exam,
        'existing_questions_json': json.dumps(existing_questions),
    })
