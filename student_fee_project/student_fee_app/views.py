

from django.shortcuts import render
from django.http import HttpResponse
from .models import  Course,Student_details, Fee
from django .views import View
from django. views.generic import ListView, DetailView


def add(request):
    return render(request, "add_student.html")

def addstudent(request):

    if request.method == "POST":

        name = request.POST['name']
        phone = request.POST['phone']
        course_id = request.POST['course_id']
        installment = request.POST['installment']
        course = Course.objects.get(course_id=course_id)
        student = Student_details.objects.create(name=name, phone=phone, course_id=course, installment=installment)
        Fee.objects.create(
            student_id=student,
            course_id=course,
            total_fee=course.course_fee,
            down_payment=0,
            payment_date=None,
            status="Pending",
            amount=0,
            balance=course.course_fee

        )
        student.save()

    courses = Course.objects.all()

    return render(
        request,
        "addstudent.html",
        {"courses": courses}
    )



class StudentListView(ListView):

    model = Student_details
    template_name = "student_details.html"
    context_object_name = "students"

    def get_queryset(self):
        return Student_details.objects.select_related(
            "course_id"
        ).order_by("name")


class CourseListView(ListView):

    model = Course
    template_name = "course_details.html"
    context_object_name = "courses"

    def get_queryset(self):
        return Course.objects.all().order_by("course_name")
    
class FeeListView(ListView):

    model = Fee
    template_name = "fee_details.html"
    context_object_name = "fees"

    def get_queryset(self):
        return Fee.objects.select_related(
            "student_id",
            "course_id"
        ).order_by("-payment_date")


# -------------------------
# DASHBOARD
# -------------------------

def dashboard(request):

    total_students = Student_details.objects.count()
    total_fees = Fee.objects.count()

    return render(
        request,
        "dashboard.html",
        {
            "total_students": total_students,
            "total_fees": total_fees
        }
    )