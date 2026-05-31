from django.contrib import admin
from .models import Exam, Question, Choice, StudentExam, StudentAnswer

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4

class QuestionAdmin(admin.ModelAdmin):
    inlines = [ChoiceInline]
    list_display = ('text', 'exam', 'points')
    list_filter = ('exam',)

class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1

class ExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_time', 'end_time', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title',)
    # We don't inline questions directly in exam if questions have their own inlines (choices), 
    # Django admin doesn't support nested inlines by default. 
    # So Teachers will create an Exam, then create Questions and add Choices to them.

class StudentExamAdmin(admin.ModelAdmin):
    list_display = ('student', 'exam', 'score', 'started_at', 'completed_at')
    list_filter = ('exam', 'student')

admin.site.register(Exam, ExamAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(StudentExam, StudentExamAdmin)
admin.site.register(StudentAnswer)
