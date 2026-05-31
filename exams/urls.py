from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('exam/<int:exam_id>/', views.take_exam, name='take_exam'),
    path('result/<int:student_exam_id>/', views.exam_result, name='exam_result'),
    # Teacher portal
    path('teacher/results/', views.teacher_results, name='teacher_results'),
    path('teacher/results/<int:exam_id>/', views.teacher_exam_detail, name='teacher_exam_detail'),
    path('teacher/builder/', views.exam_builder, name='exam_builder'),
    path('teacher/builder/<int:exam_id>/', views.exam_builder, name='exam_builder_edit'),
]
