
from django.contrib.auth import authenticate, login, logout
from decimal import Decimal
from django.db.models.aggregates import Sum
from django.forms import models
from django.shortcuts import redirect, render,get_object_or_404
from django.http import HttpResponse
from .models import  Course, Payment,Student_details, Fee
from django .views import View
from django. views.generic import ListView, DetailView

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')  # Redirect to the home page after successful login
        else:
            error_message = 'Invalid username or password.'
            return render(request, 'login.html', {'error_message': error_message})
    else:
        return render(request, 'login.html')
def logout_view(request):
    logout(request)
    return redirect('login')  # Redirect to the login page after logout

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
                duration=duration,
                down_payment=down_payment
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
    students = Student_details.objects.all()
    return render(request, "payment_form.html", {"students": students})

def addfee(request):

    if request.method == "POST":

        student_id = request.POST.get('student_id')
        payment_date = request.POST.get('payment_date')
        amount = Decimal(request.POST.get('amount'))
        student = get_object_or_404(Student_details, student_id=student_id)
        Payment.objects.create(student_id=student, payment_date=payment_date, payment_amount=amount)
        course = student.course_id
        total_fee = course.course_fee
        fee = Fee.objects.filter(
            student_id=student).first()

        if fee:
            fee.amount = amount

            fee.balance = total_fee - fee.amount
            if fee.balance <= 0:
                fee.balance = Decimal('0')
                fee.status = "closed"
            elif fee.amount > 0:
                fee.status = "Paid"
            else:
                fee.status = "Pending"

            fee.payment_date = payment_date

            fee.save()

        else:
            balance = total_fee - amount

            if amount <= 0:
                balance = total_fee
                status = "Pending"
            elif balance <= 0:
                balance = Decimal('0')
                status = "closed"
            else:
                status = "Pending"

            Fee.objects.create(
                student_id=student,
                course_id=course,
                total_fee=total_fee,
                payment_date=payment_date,
                status=status,
                amount=amount,
                balance=balance
            )

        return redirect('fee_details')

    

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
        return Course.objects.all().order_by("course_id",)
    
    
class FeeListView(ListView):

    model = Fee
    template_name = "fee_details.html"
    context_object_name = "fees"

    def get_queryset(self):
        return Fee.objects.select_related(
            "student_id",
            "course_id"
        ).order_by("fee_id")

class PaymentDetailView(ListView):
    model = Payment
    template_name = "payment_date.html"
    context_object_name = "payments"

    def get_queryset(self):
        student_id = self.kwargs["student_id"]

        return Payment.objects.filter(
            student_id=student_id
        ).order_by("payment_date")


def count(request):
 
 
 total_students = Student_details.objects.count()
 total_fees = Fee.objects.aggregate(total=Sum('total_fee'))['total'] or 0
 pending_fees = Fee.objects.aggregate(total=Sum('balance'))['total'] or 0
#  collected_fees = Fee.objects.filter(status='Paid').aggregate(total=Sum('amount'))['total'] or 0
 collected_fees = Fee.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0

 return render(request, "home.html", {"total_students": total_students,
                                         "total_fees": total_fees,
                                           "pending_fees": pending_fees, 
                                           "collected_fees": collected_fees})