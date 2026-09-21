from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [

    path('', views.login_view, name='login'),
    path('home/', views.home, name='home'),
    path('logout/', views.logout_view, name='logout'),
    path('add/', views.add, name='add'),
    path('addstudent/', views.addstudent, name='addstudent'),
    path('students', views.StudentListView.as_view(), name='student_details'),
    path('courses', views.CourseListView.as_view(), name='course_details'),
    path("payment_form/", views.payment, name="payment_form"),
    path('fees', views.FeeListView.as_view(), name='fee_details'),
    path('payment_details/<int:student_id>/', views.PaymentDetailView.as_view(), name='payment_details'),
    path('count', views.count, name='count'),  
    path('addfee', views.addfee, name='addfee'),

]