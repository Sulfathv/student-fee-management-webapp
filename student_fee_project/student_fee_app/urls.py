from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path("one/",views.one,name="one"),
    path("home",views.home,name="HOME"),
    path("student",views.student,name="STUDENT"),
    path("course",views.course,name="COURSE"),
    path("fee",views.fee,name="FEE"),
    path("add",views.form,name="ADD")
    
]