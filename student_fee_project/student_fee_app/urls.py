import django
from django.contrib import admin
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('forgot-password/', auth_views.PasswordResetView.as_view(template_name='forgot_password.html'), name='forgot_password'),
    path('reset-password/done/', auth_views.PasswordResetDoneView.as_view(template_name='reset_password_sent.html'), name='password_reset_done'),
    path('reset-password/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='reset_password.html'), name='password_reset_confirm'),
    path('reset-password/complete/', auth_views.PasswordResetCompleteView.as_view(template_name='reset_password_complete.html'), name='password_reset_complete'),
    path('', views.login_view, name='login'),
    path('home', views.home, name='home'),
    path('logout/', views.logout_view, name='logout'),
    path('add/', views.add, name='add'),
    path('addstudent/', views.addstudent, name='addstudent'),
    path('students', views.StudentListView.as_view(), name='student_details'),
    path('courses', views.CourseListView.as_view(), name='course_details'),
    path("payment_form/", views.payment, name="payment_form"),
    path('fees', views.FeeListView.as_view(), name='fee_details'),
   path('payment_details/<int:student_id>/',views.PaymentDetailView.as_view(),name='payment_details'),
    path('addfee', views.addfee, name='addfee'),
    path('add_course/', views.add_course, name='add_course'),
    path(
    "get-student-courses/",
    views.get_student_courses,
    name="get_student_courses"),
    path('editstudent/<int:student_id>/', views.editstudent, name='editstudent'),
    path('editcourse/<int:course_id>/', views.editcourse, name='editcourse'),
    path(
    "search-students/",
    views.search_students,
    name="search_students"
),
path(
    "update-offer/",
    views.update_offer,
    name="update_offer"
),


]