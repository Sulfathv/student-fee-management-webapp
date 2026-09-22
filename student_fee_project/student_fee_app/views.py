
from django.contrib.auth import authenticate, login, logout

from decimal import Decimal
from django.db.models.aggregates import Sum
from django.forms import models
from django.shortcuts import redirect, render,get_object_or_404
from django.http import HttpResponse
from .models import  Course, Payment,Student_details, Fee
from django .views import View
from django. views.generic import ListView, DetailView
from django.db.models import Q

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
    return render(request, "payment_form.html")
def addfee(request):
    # if request.method == "POST":
    #     student_id = request.POST['student_id']
    #     course_id = request.POST['course_id']
    #     total_fee = request.POST['total_fee']
    #     payment_date = request.POST['payment_date']
    #     status = request.POST['status']
    #     amount = request.POST['amount']
    #     balance = request.POST['balance']

    #     student = Student_details.objects.get(student_id=student_id)
    #     course = Course.objects.get(course_id=course_id)

    #     Fee.objects.create(
    #         student_id=student,
    #         course_id=course,
    #         total_fee=total_fee,
    #         down_payment=0,  
    #         payment_date=payment_date,
    #         status=status,
    #         amount=amount,
    #         balance=balance
    #     )

    #     return redirect('fee_details')  # Redirect to the fee details page after submission


    # students = Student_details.objects.all()
    # courses = Course.objects.all()
   


    # return render(
    #     request,
    #     "payment_form.html",
    #     {"students": students, "courses": courses}
    # )
    students = Student_details.objects.all()
    courses = Course.objects.all()

    if request.method == "POST":

        student_id = request.POST.get('student_id')
        payment_date = request.POST.get('payment_date')
        amount = Decimal(request.POST.get('amount'))
        student = get_object_or_404(Student_details, student_id=student_id)
        course = student.course_id
        total_fee = course.course_fee
        Payment.objects.create(student_id=student, payment_date=payment_date, payment_amount=amount)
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
    return render(
            request,
            "payment_form.html",
            {"students": students, "courses": courses}
        )

    return render(
            request,
            "payment_form.html",
            {"students": students, "courses": courses}
        )

    

class StudentListView(ListView):

    model = Student_details
    template_name = "student_details.html"
    context_object_name = "students"

    # def get_queryset(self):
    #     return Student_details.objects.select_related(
    #         "course_id"
    #     ).order_by("student_id")

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()
        division = self.request.GET.get("division", "").strip()

        students = Student_details.objects.select_related(
            "course_id"
        )

        if query:
            students = students.filter(
                name__icontains=query
            ) | students.filter(
                phone__icontains=query
            ) | students.filter(
                course_id__course_name__icontains=query
            ) | students.filter(
                division__icontains=query
            )

        if division:
            students= students.filter(
                division=division
            )

        return students.order_by("student_id")


class CourseListView(ListView):

    model = Course
    template_name = "course_details.html"
    context_object_name = "courses"

    # def get_queryset(self):
    #     return Course.objects.all().order_by("course_id")

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()

        courses = Course.objects.all()

        if query:
            courses = courses.filter(
                course_name__icontains=query
            ) | courses.filter(
                duration__icontains=query
            ) | courses.filter(
                course_fee__icontains=query
            )

        return courses.order_by("course_id")
    
class FeeListView(ListView):

    model = Fee
    template_name = "fee_details.html"
    context_object_name = "fees"

    # def get_queryset(self):
    #     return Fee.objects.select_related(
    #         "student_id",
    #         "course_id"
    #     ).order_by("fee_id")

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "").strip()

        fees = Fee.objects.select_related(
            "student_id",
            "course_id"
        )

        if query:
            month_numbers = {
                "january": 1,
                "february": 2,
                "march": 3,
                "april": 4,
                "may": 5,
                "june": 6,
                "july": 7,
                "august": 8,
                "september": 9,
                "october": 10,
                "november": 11,
                "december": 12,
            }

            month = month_numbers.get(query.lower())

            if month:
                fees = fees.filter(payment_date__month=month)
            else:
                fees = fees.filter(
                    student_id__name__icontains=query
                )

        if status:
            fees = fees.filter(status=status)

        return fees.order_by("fee_id")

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
 total_fees = Fee.objects.aggregate(total=Sum('course_id__course_fee'))['total'] or 0
 pending_fees = Fee.objects.filter(status='Pending').aggregate(total=Sum('balance'))['total'] or 0
 collected_fees = Fee.objects.filter(status='Paid').aggregate(total=Sum('amount'))['total'] or 0
 return render(request, "webapp.html", {"total_students": total_students,
                                         "total_fees": total_fees,
                                           "pending_fees": pending_fees, 
                                           "collected_fees": collected_fees})

def student_details(request):
    query = request.GET.get('q', '').strip()

    if query:
        students = Student_details.objects.filter(
            name__icontains=query
        ) | Student_details.objects.filter(
            phone__icontains=query
        )
    else:
        students = Student_details.objects.all()

    return render(request, 'student_details.html', {
        'students': students,
        'query': query
    })