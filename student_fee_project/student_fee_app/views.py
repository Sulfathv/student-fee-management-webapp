

from django.db.models.aggregates import Sum
from django.forms import models
from django.shortcuts import redirect, render
from django.http import HttpResponse
from .models import  Course,Student_details, Fee
from django .views import View
from django. views.generic import ListView, DetailView


def add(request):
    return render(request, "add_student.html")

def home(request):
    return render(request, "home.html")

def addstudent(request):
    courses = Course.objects.all()
    if request.method == "POST":

        name = request.POST['name']
        phone = request.POST['phone']
        installment = request.POST['installment']
        division = request.POST['division']
        course_name = request.POST['course_name']
        course_fee = request.POST['course_fee']
        duration = request.POST['duration']
        down_payment = request.POST['down_payment']
        payment_date = request.POST['payment_date']
        courses = Course.objects.create(
                
                course_name=course_name,
                course_fee=course_fee,
                duration=duration
            )
        student = Student_details.objects.create(name=name, phone=phone, course_id=courses, division=division, installment=installment)
        balance = float(course_fee) - float(down_payment)
        if float(down_payment) >0:
            status = "Paid"
        else:
            status = "Pending"
        Fee.objects.create(
            student_id=student,
            course_id=courses,
            total_fee=courses.course_fee,
            down_payment=down_payment,
            payment_date=payment_date,
            status=status,
            amount=down_payment,
            balance=balance

        )
        return redirect('home')  # Redirect to the same page after submission

    

    return render(
        request,
        "add_student.html",
        {"courses": courses}
    )
def payment(request):
    return render(request, "payment_form.html")
def addfee(request):
    if request.method == "POST":
        student_id = request.POST['student_id']
        course_id = request.POST['course_id']
        total_fee = request.POST['total_fee']
        payment_date = request.POST['payment_date']
        status = request.POST['status']
        amount = request.POST['amount']
        balance = request.POST['balance']

        student = Student_details.objects.get(student_id=student_id)
        course = Course.objects.get(course_id=course_id)

        Fee.objects.create(
            student_id=student,
            course_id=course,
            total_fee=total_fee,
            down_payment=0,  
            payment_date=payment_date,
            status=status,
            amount=amount,
            balance=balance
        )


    students = Student_details.objects.all()
    courses = Course.objects.all()
    return redirect('fee_details')  # Redirect to the fee details page after submission

    return render(
        request,
        "fee_details.html",
        {"students": students, "courses": courses}
    )




class StudentListView(ListView):

    model = Student_details
    template_name = "student_details.html"
    context_object_name = "students"

    def get_queryset(self):
        return Student_details.objects.select_related(
            "course_id"
        ).order_by("student_id")


class CourseListView(ListView):

    model = Course
    template_name = "course_details.html"
    context_object_name = "courses"

    def get_queryset(self):
        return Course.objects.prefetch_related(
            "student_details_set"
        ).order_by("course_id",)
    
class FeeListView(ListView):

    model = Fee
    template_name = "fee_details.html"
    context_object_name = "fees"

    def get_queryset(self):
        return Fee.objects.select_related(
            "student_id",
            "course_id"
        ).order_by("fee_id")


def count(request):
 
 
 total_students = Student_details.objects.count()
 total_fees = Fee.objects.aggregate(total=Sum('total_fee'))['total'] or 0
 pending_fees = Fee.objects.aggregate(total=Sum('balance'))['total'] or 0
#  collected_fees = Fee.objects.filter(status='Paid').aggregate(total=Sum('amount'))['total'] or 0
 collected_fees = Fee.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0
 print("Total Students:", total_students)
 print("Total Fees:", total_fees)   
 print("Pending Fees:", pending_fees)
 print("Collected Fees:", collected_fees)
 print("DATA:", total_students, total_fees, pending_fees, collected_fees)

 return render(request, "home.html", {"total_students": total_students,
                                         "total_fees": total_fees,
                                           "pending_fees": pending_fees, 
                                           "collected_fees": collected_fees})