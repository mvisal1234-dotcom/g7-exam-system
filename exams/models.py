from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Exam(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_time = models.DateTimeField(help_text="When the exam becomes available")
    end_time = models.DateTimeField(help_text="When the exam closes")
    duration_minutes = models.PositiveIntegerField(help_text="Duration of the exam in minutes")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

    @property
    def is_currently_available(self):
        now = timezone.now()
        return self.is_active and self.start_time <= now <= self.end_time

class Question(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    points = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.exam.title} - Question {self.pk}"

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text

class StudentExam(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='taken_exams')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    score = models.IntegerField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'exam')

    def __str__(self):
        return f"{self.student.username} - {self.exam.title}"

class StudentAnswer(models.Model):
    student_exam = models.ForeignKey(StudentExam, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        unique_together = ('student_exam', 'question')

    def __str__(self):
        return f"{self.student_exam.student.username} - {self.question.pk}"
