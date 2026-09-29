
from django.contrib.auth import authenticate, login, logout

from decimal import Decimal
from django.db.models.aggregates import Sum
from django.forms import models
from django.shortcuts import redirect, render,get_object_or_404
from django.http import HttpResponse, JsonResponse
from .models import  Course, Payment,Student_details, Fee 
from django .views import View
from django. views.generic import ListView, DetailView
from django.db.models import Count,Q
from datetime import date


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')  # Redirect to the home page if the user is already logged in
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
def home(request):
    total_students = Student_details.objects.count()
    students = Student_details.objects.all()

    total_fees = Fee.objects.aggregate(
        total=Sum('course_id__course_fee')
    )['total'] or 0

    total_down_payment = Student_details.objects.aggregate(
        total=Sum('down_payment')
    )['total'] or 0

    total_payments = Payment.objects.filter(
        payment_type="Installment"
    ).aggregate(
        total=Sum('payment_amount')
    )['total'] or 0

    collected_fees = total_down_payment + total_payments

    pending_fees = total_fees - collected_fees

    fees = Fee.objects.select_related(
        'student_id',
        'course_id'
    ).order_by('-payment_date')

    return render(request, 'home.html', {
        'total_students': total_students,
        'total_fees': total_fees,
        'pending_fees': pending_fees,
        'collected_fees': collected_fees,
        'fees': fees,
        'students': students
    })

    


    
   

def add(request):
    return render(request, "add_student.html")




def addstudent(request):

    courses= Course.objects.all()

    if request.method == "POST":

        name = request.POST.get("name")
        phone = request.POST.get("phone")
        course_id = request.POST.get("course_id")
        division = request.POST.get("division")
        installment = request.POST.get("installment")
        down_payment = request.POST.get("down_payment")
        payment_date = request.POST.get("payment_date")

      
        # Selected course
        course = Course.objects.get(
            course_id=course_id
        )

        # Course details
        course_fee = Course.course_fee
        duration = Course.duration

        # Installment count
        installment = duration

        # Create student
        student = Student_details.objects.create(
            name=name,
            phone=phone,
            course_id=course,
            down_payment=down_payment,
            installment=installment,
            division=division,
            status="pending",
            
           
        )

        # Balance after down payment
        balance = course_fee - down_payment
       

        if balance <= 0:
            balance = Decimal("0")
            student.status = "Paid"
        else:
            student.status = "Pending"

            student.save()

        # Create Fee
        Fee.objects.create(
            student_id=student,
            course_id=course,
            total_fee=course_fee,
            payment_date=payment_date,
           
            amount=down_payment,
            balance=balance,
            
            
        )

        # Save Down Payment
        if down_payment > 0:
            Payment.objects.create(
                student_id=student,
                payment_date=payment_date,
                payment_amount=down_payment,
                payment_type="Down Payment",
                installment_number=None
            )

        return redirect("home")

    return render(
        request,
        "add_student.html",
        {"courses": courses}
    )
  

def payment(request):
    return render(request, "payment_form.html")


def addfee(request):
    students = Student_details.objects.all()
    courses = Course.objects.all()

    if request.method == "POST":

        student_name = request.POST.get("student_name")
        payment_date = request.POST.get("payment_date")
        amount = Decimal(request.POST.get("amount"))

        student = Student_details.objects.get(name=student_name)

        course = student.course_id
        total_fee = course.course_fee

        today = date.today()
        due_date = date(today.year, today.month, 10)

        # Count only Installment payments
        installment_count = Payment.objects.filter(
            student_id=student,
            payment_type="Installment"
        ).count()

        next_installment = installment_count + 1

        # Save payment
        Payment.objects.create(
            student_id=student,
            payment_date=payment_date,
            payment_amount=amount,
            payment_type="Installment",
           
            installment_number=next_installment
        )

        # Get Fee
        fee = Fee.objects.filter(
            student_id=student
        ).first()

        # Total amount paid including Down Payment
        total_paid = Payment.objects.filter(
            student_id=student
        ).aggregate(
            total=Sum("payment_amount")
        )["total"] or Decimal("0")

        balance = total_fee - total_paid

        if balance <= 0:
            balance = Decimal("0")
            student.status = "Closed"

        elif amount > 0:
            student.status = "Paid"

        else:
            student.status = "Pending"

        if fee:

            fee.amount = amount
            fee.balance = balance
            fee.payment_date = payment_date
            fee.due_date = due_date
            fee.save()

        else:

            Fee.objects.create(
                student_id=student,
                course_id=course,
                total_fee=total_fee,
                due_date=due_date,
                payment_date=payment_date,
                amount=amount,
                balance=balance
            )

        student.save()

        return redirect("fee_details")

    return render(
        request,
        "payment_form.html",
        {
            "students": students,
            "courses": courses
        }
    )
    

   

def add_course(request):
    if request.method == "POST":
        course_name = request.POST.get("course_name")
        duration = request.POST.get("duration")
        course_fee = request.POST.get("course_fee")

        Course.objects.create(
            course_name=course_name,
            duration=duration,
            course_fee=course_fee
        )

        return redirect("course_details")

    return render(request, "add_course.html")

def editstudent(request, student_id):
    student = get_object_or_404(
        Student_details,
        student_id=student_id
    )

    if request.method == "POST":
        student.name = request.POST.get("name")
        student.phone = request.POST.get("phone")
        student.division = request.POST.get("division")

        course_id = request.POST.get("course_id")

        if course_id:
            student.course_id = Course.objects.get(
                course_id=course_id
            )

        student.save()

        return redirect("student_details")

    return redirect("student_details")
    

def editcourse(request, course_id):
    course = get_object_or_404(Course, course_id=course_id)

    if request.method == "POST":
        course.course_name = request.POST.get("course_name")
        course.course_fee = request.POST.get("course_fee")
        course.duration = request.POST.get("duration")

        course.save()

        return redirect("course_details")

    return redirect("course_details")




class StudentListView(ListView):

    model = Student_details
    template_name = "student_details.html"
    context_object_name = "students"

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()
        division = self.request.GET.get("division", "").strip()

        students=Student_details.objects.select_related(
            "course_id"
              ).annotate(
            installment_count=Count(
                "payments",
                filter=Q(
                    payments__payment_type="Installment"
                )
            )
        )

        if query:
            students = students.filter(
                Q(name__icontains=query) |
                Q(phone__icontains=query) |
                Q(studentcourse__course__course_name__icontains=query) |
                Q(division__icontains=query)
            ).distinct()

        if division:
            students = students.filter(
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

        payments = Payment.objects.filter(
            student_id=student_id
        ).order_by("payment_date", "id")

        installment_number = 0

        for payment in payments:

            if payment.payment_type.lower() == "installment":
                installment_number += 1
                payment.display_installment = installment_number
            else:
                payment.display_installment = None

        return payments

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        student_id = self.kwargs["student_id"]

        student = Student_details.objects.get(
            student_id=student_id
        )

        fee = Fee.objects.get(
            student_id=student
        )

        # Installment payments ONLY
        installment_paid = Payment.objects.filter(
            student_id=student,
            payment_type__iexact="Installment"
        ).aggregate(
            total=Sum("payment_amount")
        )["total"] or Decimal("0")

        down_payment = student.down_payment or Decimal("0")

        # Total paid = Down Payment + Installments
        total_paid = installment_paid +down_payment

        # Balance
        balance = fee.total_fee - total_paid

        if balance < 0:
            balance = Decimal("0")

        context["student"] = student
        context["fee"] = fee
        context["paid"] = total_paid
        context["down_payment"] = down_payment
        context["installment_paid"] = installment_paid
        context["balance"] = balance

        return context
 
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

from django.http import JsonResponse

def get_student_course(request):
    student_id = request.GET.get("student_id")

    student = Student_details.objects.get(
        student_id=student_id
    )

    return JsonResponse({
        "course_name": student.course_id.course_name
    })