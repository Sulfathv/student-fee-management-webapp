from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('add', views.add, name='add'),
    path('addstudent', views.addstudent, name='addstudent'),
    path('students', views.StudentListView.as_view(), name='student_details'),
    path('courses', views.CourseListView.as_view(), name='course_details'),
    path('fees', views.FeeListView.as_view(), name='fee_details'),
    path('dashboard', views.dashboard, name='dashboard'),
]