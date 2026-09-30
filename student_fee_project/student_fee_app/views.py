

from decimal import Decimal

from django.db.models.aggregates import Sum
from django.forms import models
from django.shortcuts import redirect, render,get_object_or_404
<<<<<<< HEAD
from django.http import HttpResponse
from .models import  Course, Payment,Student_details, Fee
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

=======
from django.http import HttpResponse, JsonResponse
from .models import  Course, Payment,Student_details, Fee ,Enrollment
from django .views import View
from django. views.generic import ListView, DetailView
from django.db.models import Count,Q
from datetime import date
from django.http import JsonResponse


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
        total=Sum("total_fee")
    )["total"] or Decimal("0")

    total_down_payment = Student_details.objects.aggregate(
        total=Sum("down_payment")
    )["total"] or Decimal("0")

    total_payments = Payment.objects.filter(
        payment_type__iexact="Installment"
    ).aggregate(
        total=Sum("payment_amount")
    )["total"] or Decimal("0")

    collected_fees = total_down_payment + total_payments
    pending_fees = total_fees - collected_fees

    if pending_fees < 0:
        pending_fees = Decimal("0")

    fees = Fee.objects.select_related(
        "enrollment__student",
        "enrollment__course"
    ).order_by("-payment_date")

    return render(request, "home.html", {
        "total_students": total_students,
        "total_fees": total_fees,
        "pending_fees": pending_fees,
        "collected_fees": collected_fees,
        "fees": fees,
        "students": students,
    })


    
   

def add(request):
    return render(request, "add_student.html")



def addstudent(request):

    courses = Course.objects.all()

    if request.method == "POST":

        name = request.POST.get("name")
        phone = request.POST.get("phone")
        course_id = request.POST.get("course_id")
        division = request.POST.get("division")

        down_payment = Decimal(
            request.POST.get("down_payment") or "0"
        )

        payment_date = request.POST.get("payment_date")

        # Selected course
        course = Course.objects.get(
            course_id=course_id
        )

        # Course details
        course_fee = course.course_fee
        duration = course.duration

        # Installment = total course duration
        installment = duration

        # Balance after down payment
        balance = course_fee - down_payment

        if balance <= 0:
            balance = Decimal("0")
            status = "Paid"
        else:
          status = "Pending"

        # Create Student
        student=Student_details.objects.create(
            name=name,
            phone=phone,
            course_id=course,
            down_payment=down_payment,
            installment=installment,
            division=division,
            status=status
        )
        enrollment = Enrollment.objects.create(
            student=student,
            course=course,
            down_payment=down_payment,
            installment=installment,
            division=division,
            status=status
        )


        # Create Fee
        Fee.objects.create(
            enrollment=enrollment,   # if your Fee model requires Enrollment, see note below
            total_fee=course_fee,
            
            payment_date=payment_date,
            amount=down_payment,
            balance=balance
>>>>>>> 9d95bd9 (add models.py and edit views.py)
        )
        return redirect('home')  # Redirect to the same page after submission

<<<<<<< HEAD
    
=======
        # Save Down Payment
        if down_payment > 0:

            Payment.objects.create(
                enrollment=enrollment,   # if your Payment model requires Enrollment
                payment_date=payment_date,
                payment_amount=down_payment,
                payment_type="Down Payment",
                installment_number=None
            )

        return redirect("home")
>>>>>>> 9d95bd9 (add models.py and edit views.py)

    return render(
        request,
        "add_student.html",
        {"courses": courses}
    )
def payment(request):
<<<<<<< HEAD
    students = Student_details.objects.all()
    return render(request, "payment_form.html", {"students": students})
=======
    return render(request, "payment_form.html")
>>>>>>> 9d95bd9 (add models.py and edit views.py)

def addfee(request):

    if request.method == "POST":

<<<<<<< HEAD
        student_id = request.POST.get('student_id')
        payment_date = request.POST.get('payment_date')
        amount = Decimal(request.POST.get('amount'))
        student = get_object_or_404(Student_details, student_id=student_id)
        Payment.objects.create(student_id=student, payment_date=payment_date, payment_amount=amount)
        course = student.course_id
        total_fee = course.course_fee
        fee = Fee.objects.filter(
            student_id=student).first()
=======
        enrollment_id=request.POST.get("enrollment_id")
        # course_id=request.POST.get("course_id")
        payment_date = request.POST.get("payment_date")
        amount = Decimal(request.POST.get("amount"))

        print("ENROLLMENT ID FROM FORM:", enrollment_id)
     
        enrollment=Enrollment.objects.select_related(
            "student",
            "course"
        ).get(
            id=enrollment_id
        )

        # Course from Enrollment
        course = enrollment.course
        total_fee = course.course_fee

        # Due date = 10th of current month
        today = date.today()
        due_date = date(
            today.year,
            today.month,
            10
        )

        # Count only installment payments
        installment_count = Payment.objects.filter(
            enrollment=enrollment,
            payment_type__iexact="Installment"
        ).count()

        next_installment = installment_count + 1

        # Save Payment
        Payment.objects.create(
            enrollment=enrollment,
            payment_date=payment_date,
            payment_amount=amount,
            payment_type="Installment",
            installment_number=next_installment
        )

        # Get Fee
        fee = Fee.objects.filter(
            enrollment=enrollment
        ).first()

        # Total installment payments
        installment_paid = Payment.objects.filter(
            enrollment=enrollment,
            payment_type__iexact="Installment"
        ).aggregate(
            total=Sum("payment_amount")
        )["total"] or Decimal("0")

        # Down payment from Enrollment
        down_payment = enrollment.down_payment or Decimal("0")

        # Total paid
        total_paid = down_payment + installment_paid

        # Balance
        balance = total_fee - total_paid

        if balance < 0:
            balance = Decimal("0")

        # Status
        if balance == 0:
            enrollment.status = "Closed"
        elif amount > 0:
            enrollment.status = "Paid"
        else:
            enrollment.status = "Pending"
>>>>>>> 9d95bd9 (add models.py and edit views.py)

        enrollment.save()

        # Update existing Fee
        if fee:
<<<<<<< HEAD
=======

            fee.total_fee = total_fee
>>>>>>> 9d95bd9 (add models.py and edit views.py)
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

        # Create Fee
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
                enrollment=enrollment,
                total_fee=total_fee,
                payment_date=payment_date,
                status=status,
                amount=amount,
                balance=balance
            )

<<<<<<< HEAD
        return redirect('fee_details')

    

=======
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




>>>>>>> 9d95bd9 (add models.py and edit views.py)
class StudentListView(ListView):
    model = Student_details
    template_name = "student_details.html"
    context_object_name = "students"

    def get_queryset(self):
<<<<<<< HEAD
        return Student_details.objects.select_related(
            "course_id"
        ).order_by("student_id")


=======

        query = self.request.GET.get("q", "").strip()
        division = self.request.GET.get("division", "").strip()

        students = Student_details.objects.select_related(
            "course_id"
        )

        if query:
            students = students.filter(
                Q(name__icontains=query) |
                Q(phone__icontains=query) |
                Q(course_id__course_name__icontains=query) |
                Q(division__icontains=query)
            )

        if division:
            students = students.filter(
                division=division
            )

        students = students.order_by("student_id")

        for student in students:

            # IMPORTANT:
            # Student + Course match ചെയ്ത് correct Enrollment എടുക്കുന്നു
            enrollment = Enrollment.objects.filter(
                student_id=student.student_id,
                course_id=student.course_id
            ).first()

            # Default values
            student.display_installment = "0/" + str(
                student.installment or 0
            )

            student.display_status = "Pending"

            if enrollment:

                total_fee = (
                    student.course_id.course_fee
                    or Decimal("0")
                )

                # Down payment
                down_payment = (
                    enrollment.down_payment
                    or Decimal("0")
                )

                # Only installment payments
                installment_paid = (
                    Payment.objects.filter(
                        enrollment=enrollment,
                        payment_type__iexact="Installment"
                    ).aggregate(
                        total=Sum("payment_amount")
                    )["total"]
                    or Decimal("0")
                )

                # Total paid
                total_paid = (
                    down_payment + installment_paid
                )

                # Balance
                balance = total_fee - total_paid

                if balance <= 0:

                    # Full fee paid
                    student.display_installment = (
                        f"{student.installment}/{student.installment}"
                    )

                    student.display_status = "Closed"

                elif total_paid > 0:

                    # Partially paid
                    installment_count = Payment.objects.filter(
                        enrollment=enrollment,
                        payment_type__iexact="Installment"
                    ).count()

                    student.display_installment = (
                        f"{installment_count}/{student.installment}"
                    )

                    student.display_status = "Paid"

                else:

                    student.display_installment = (
                        f"0/{student.installment}"
                    )

                    student.display_status = "Pending"

        return students
>>>>>>> 9d95bd9 (add models.py and edit views.py)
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
<<<<<<< HEAD
        return Fee.objects.select_related(
            "student_id",
            "course_id"
        ).order_by("fee_id")
=======
        query = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "").strip()

        fees = Fee.objects.select_related(
            "enrollment",
    "enrollment__student",
    "enrollment__course"
        )
>>>>>>> 9d95bd9 (add models.py and edit views.py)

class PaymentDetailView(ListView):
    model = Payment
    template_name = "payment_date.html"
    context_object_name = "payments"

    def get_queryset(self):
        student_id = self.kwargs["student_id"]

<<<<<<< HEAD
        return Payment.objects.filter(
            student_id=student_id
        ).order_by("payment_date")
=======
        enrollment = Enrollment.objects.filter(
            student_id=student_id
        ).first()

        if not enrollment:
            return Payment.objects.none()

        payments = Payment.objects.filter(
            enrollment=enrollment
        ).order_by("payment_date", "id")
>>>>>>> 9d95bd9 (add models.py and edit views.py)


<<<<<<< HEAD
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
=======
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

        enrollment = Enrollment.objects.filter(
            student=student
        ).first()

        if not enrollment:
            context["student"] = student
            context["enrollment"] = None
            context["fee"] = None
            context["paid"] = Decimal("0")
            context["down_payment"] = Decimal("0")
            context["installment_paid"] = Decimal("0")
            context["balance"] = Decimal("0")
            return context

        fee = Fee.objects.filter(
            enrollment=enrollment
        ).first()

        installment_paid = Payment.objects.filter(
            enrollment=enrollment,
            payment_type__iexact="Installment"
        ).aggregate(
            total=Sum("payment_amount")
        )["total"] or Decimal("0")

        down_payment = enrollment.down_payment or Decimal("0")

        total_paid = down_payment + installment_paid

        if fee:
            balance = fee.total_fee - total_paid
        else:
            balance = enrollment.course.course_fee - total_paid

        if balance < 0:
            balance = Decimal("0")

        context["student"] = student
        context["enrollment"] = enrollment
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


def get_student_courses(request):

    name = request.GET.get("name", "").strip()

    enrollments = Enrollment.objects.filter(
        student__name__iexact=name
    ).select_related("student", "course")

    data = []

    for enrollment in enrollments:
        data.append({
            "enrollment_id": enrollment.id,
            "course_name": enrollment.course.course_name,
        })

    return JsonResponse(data, safe=False)


>>>>>>> 9d95bd9 (add models.py and edit views.py)
