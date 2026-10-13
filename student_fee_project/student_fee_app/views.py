from django.contrib.auth import authenticate, login, logout

from decimal import Decimal, InvalidOperation
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models.aggregates import Max, Sum
from django.db.models.expressions import OuterRef, Subquery
from django.forms import models
from django.shortcuts import redirect, render,get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.template import context
from .models import  Course, Payment,Student_details, Fee ,Enrollment, CourseOffer
from django .views import View
from django. views.generic import ListView, DetailView
from django.db.models import Count,Q
from datetime import date, timedelta
from django.http import JsonResponse
from dateutil.relativedelta import relativedelta
from django.contrib import messages
from calendar import monthrange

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

    # ---------------------------------------------
    # SELECTED MONTH
    # ---------------------------------------------

    selected_month = request.GET.get("month", "").strip()
    current_year = date.today().year
    valid_month_values = {f"{current_year}-{month:02d}" for month in range(1, 13)}
    if selected_month not in valid_month_values:
        selected_month = ""

    payment_queryset = Payment.objects.all()

    pending_fee_queryset = Fee.objects.filter(
        installment_number__isnull=False,
        balance__gt=0
    )

    # ---------------------------------------------
    # MONTH FILTER
    # ---------------------------------------------

    if selected_month:

        try:
            year, month = map(
                int,
                selected_month.split("-")
            )

            payment_queryset = Payment.objects.filter(
                payment_date__year=year,
                payment_date__month=month
            )

            pending_fee_queryset = Fee.objects.filter(
                installment_number__isnull=False,
                due_date__year=year,
                due_date__month=month,
                balance__gt=0
            )

        except (ValueError, TypeError):

            selected_month = ""
            payment_queryset = Payment.objects.all()
            pending_fee_queryset = Fee.objects.filter(
                installment_number__isnull=False,
                balance__gt=0
            )
    #students who have spenging in the selected month
    # 
    pending_fee_rows = pending_fee_queryset.values(
        "enrollment__student__name",
        "enrollment__student__student_reg",
        "enrollment__course__course_name",
        "installment_number",
        "due_date",
        "balance"
    ).order_by("due_date", "enrollment_id", "installment_number")
    page_obj = Paginator(pending_fee_rows, 25).get_page(request.GET.get("page"))
    today = date.today()
    for row in page_obj.object_list:
        due_date = row["due_date"]
        if due_date is None:
            row["due_status"] = "Date not set"
            row["due_status_class"] = "unknown"
        elif due_date < today:
            row["due_status"] = "Overdue"
            row["due_status_class"] = "overdue"
        elif due_date <= today + timedelta(days=30):
            row["due_status"] = "Due soon"
            row["due_status_class"] = "soon"
        else:
            row["due_status"] = "Upcoming"
            row["due_status_class"] = "upcoming"
    # ---------------------------------------------
    # TOTAL FEES
    # ---------------------------------------------

    course_fee_rows = Fee.objects.values(
        "enrollment_id"
    ).annotate(
        course_total=Max("total_fee")
    )

    total_fees = sum(
        row["course_total"] or Decimal("0")
        for row in course_fee_rows
    )

    # ---------------------------------------------
    # COLLECTED FEES
    # ---------------------------------------------

    collected_fees = payment_queryset.aggregate(
        total=Sum("payment_amount")
    )["total"] or Decimal("0")

    # ---------------------------------------------
    # PENDING FEES
    # ---------------------------------------------
    if not selected_month:
        total_fees-collected_fees
        all_collected=Payment.objects.aggregate(
            total=Sum("payment_amount")
        )["total"] or Decimal("0")
        pending_fees = total_fees - all_collected
    else:
        pending_fees = pending_fee_queryset.aggregate(
            total=Sum("balance")
        )["total"] or Decimal("0")
    pending_fees = max(pending_fees, Decimal("0"))
    # ---------------------------------------------
    # HOME PAGE TRANSACTIONS
    #
    # ONE ROW PER ENROLLMENT
    # ONLY LATEST PAYMENT
    # ---------------------------------------------

    latest_payment_id = Payment.objects.filter(
        enrollment_id=OuterRef("enrollment_id")
    ).order_by(
        "-payment_date",
        "-id"
    ).values("id")[:1]

    latest_payments = list(
    Payment.objects.filter(
        id=Subquery(latest_payment_id)
    ).select_related(
        "enrollment__student",
        "enrollment__course"
    ).order_by(
        "-payment_date",
        "-id"
    )
)

    for payment in latest_payments:

     enrollment = payment.enrollment

    # Course total fee
     total_fee = Fee.objects.filter(
        enrollment=enrollment
     ).values_list(
        "total_fee",
        flat=True
     ).first() or Decimal("0")

    # Total amount paid for this enrollment
     total_paid = Payment.objects.filter(
        enrollment=enrollment
     ).aggregate(
        total=Sum("payment_amount")
     )["total"] or Decimal("0")

    # Balance after latest payment
     payment.home_balance = total_fee - total_paid

     if payment.home_balance < Decimal("0"):
        payment.home_balance = Decimal("0")
     payment.home_due_date = Fee.objects.filter(
        enrollment=enrollment,
        installment_number=payment.installment_number
     ).values_list(
        "due_date",
        flat=True
     ).first()
    # ---------------------------------------------
    # MONTH DROPDOWN
    # ---------------------------------------------
    months = []
    for month in range(1, 13):
        month_value = f"{current_year}-{month:02d}"
        month_name = date(current_year, month, 1).strftime("%B %Y")
        months.append((month_value, month_name))
    selected_month_label = dict(months).get(selected_month, "")
    # ---------------------------------------------
    # RETURN
    # ---------------------------------------------

    return render(
        request,
        "home.html",
        {
            "total_students": total_students,
            "total_fees": total_fees,
            "pending_fees": pending_fees,
            "collected_fees": collected_fees,

            # IMPORTANT
            "latest_payments": latest_payments,

            "students": students,
            "months": months,
            "selected_month": selected_month,
            "selected_month_label": selected_month_label,
            "pending_fee_rows": page_obj.object_list,
            "page_obj": page_obj,
        }
    )
def add(request):
    return render(request, "add_student.html")


def addstudent(request):

    courses = Course.objects.all()

    # Active common offer
    offer = CourseOffer.objects.filter(
        is_active=True
    ).first()

    # Show discounted fee in Add Student form
    for c in courses:

        if offer:
            discount = (
                c.course_fee * offer.offer_value
            ) / Decimal("100")

            c.final_fee = c.course_fee - discount

        else:
            c.final_fee = c.course_fee

    if request.method == "POST":

        student_reg = request.POST.get("student_reg")
        
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        course_id = request.POST.get("course_id")
        division = request.POST.get("division")

        down_payment = Decimal(
            request.POST.get("down_payment") or "0"
        )

        payment_date = request.POST.get("payment_date")

        # ---------------------------------
        # SELECT COURSE
        # ---------------------------------

        course = Course.objects.get(
            course_id=course_id
        )

        # ---------------------------------
        # COURSE FEE + OFFER
        # ---------------------------------

        original_course_fee = course.course_fee

        if offer:
            discount = (
                original_course_fee * offer.offer_value
            ) / Decimal("100")

            course_fee = original_course_fee - discount

        else:
            course_fee = original_course_fee

        # ---------------------------------
        # INSTALLMENT COUNT
        # ---------------------------------

        installment = course.duration

        # ---------------------------------
        # BALANCE AFTER DOWN PAYMENT
        # ---------------------------------

        balance = course_fee - down_payment

        if balance <= 0:
            balance = Decimal("0")
            status = "Paid"
        else:
            status = "Pending"

        # ---------------------------------
        # CREATE STUDENT
        # ---------------------------------

        student = Student_details.objects.create(
            student_reg=student_reg,
            
            name=name,
            phone=phone,
            course_id=course,
            course_fee=course_fee,
            down_payment=down_payment,
            remaining_amount=balance,
            installment=installment,
            division=division,
            status=status
        )

        # ---------------------------------
        # CREATE ENROLLMENT
        # ---------------------------------

        if payment_date:
            joining_date = date.fromisoformat(payment_date)
        else:
            joining_date = date.today()
        

        enrollment = Enrollment.objects.create(
            student=student,
            course=course,
            enrollment_date=joining_date,
            down_payment=down_payment,
            installment=installment,
            division=division,
            status=status
        )

        # ---------------------------------
        # INSTALLMENT AMOUNT
        # ---------------------------------

        if installment > 0:
            installment_amount = (
                balance / Decimal(installment)
            ).quantize(Decimal("0.01"))
        else:
            installment_amount = Decimal("0.00")

        
       
        # ---------------------------------
        # CREATE INSTALLMENT FEE ROWS
        # ---------------------------------

        for i in range(1, installment + 1):

            # Calculate month
            total_months = (
                joining_date.year * 12
                + joining_date.month
                - 1
                + i
            )

            due_year = total_months // 12
            due_month = total_months % 12 + 1

            # Always due on 10th
            due_date = date(
                due_year,
                due_month,
                10
            )

            # Last installment gets rounding balance
            if i == installment:

                previous_amount = (
                    installment_amount
                    * (installment - 1)
                )

                amount = balance - previous_amount

            else:
                amount = installment_amount

            Fee.objects.create(
                enrollment=enrollment,
                total_fee=course_fee,
                due_date=due_date,
                payment_date=None,
                amount=amount,
                balance=amount,
                installment_number=i
            )

        # ---------------------------------
        # SAVE DOWN PAYMENT
        # ---------------------------------

        if down_payment > 0:

            Payment.objects.create(
                enrollment=enrollment,
                payment_date=payment_date,
                payment_amount=down_payment,
                payment_type="Down Payment",
                installment_number=None
            )

        return redirect("home")

    return render(
        request,
        "add_student.html",
        {
            "courses": courses
        }
    )
def payment(request):
    return render(request, "payment_form.html")

def addfee(request):

    students = Student_details.objects.all()
    courses = Course.objects.all()

    if request.method == "POST":
        def reject_payment(message):
            messages.error(request, message)
            return redirect("home")

        enrollment_id = request.POST.get("enrollment_id", "").strip()
        raw_amount = request.POST.get("amount", "").strip()
        raw_payment_date = request.POST.get("payment_date", "").strip()

        try:
            amount = Decimal(raw_amount)
        except (InvalidOperation, TypeError):
            return reject_payment("Enter a valid payment amount.")

        if not amount.is_finite() or amount <= 0:
            return reject_payment("Payment amount must be greater than ₹0.00.")
        try:
            normalized_amount = amount.quantize(Decimal("0.01"))
        except InvalidOperation:
            return reject_payment("Enter a payment amount with at most 2 decimal places.")
        if amount != normalized_amount:
            return reject_payment("Payment amount can have at most 2 decimal places.")

        try:
            payment_date = date.fromisoformat(raw_payment_date)
        except (TypeError, ValueError):
            return reject_payment("Choose a valid payment date.")

        try:
            enrollment_pk = int(enrollment_id)
        except (TypeError, ValueError):
            return reject_payment("Select a student and course before saving the payment.")

        with transaction.atomic():
            enrollment = Enrollment.objects.select_related("student", "course").filter(
                pk=enrollment_pk
            ).first()
            if enrollment is None:
                return reject_payment("That student enrollment could not be found. Select it again.")

            fees = list(
                Fee.objects.select_for_update().filter(
                    enrollment=enrollment,
                    installment_number__isnull=False,
                    balance__gt=0
                ).order_by("installment_number")
            )
            outstanding_balance = sum((fee.balance for fee in fees), Decimal("0.00"))
            if outstanding_balance <= 0:
                return reject_payment("This enrollment has no outstanding balance.")
            if amount > outstanding_balance:
                return reject_payment(
                    f"Payment exceeds the outstanding balance of ₹{outstanding_balance:.2f}. "
                    "Enter that amount or less."
                )

            Payment.objects.create(
                enrollment=enrollment,
                payment_date=payment_date,
                payment_amount=amount,
                payment_type="Installment",
                installment_number=fees[0].installment_number
            )

            remaining_payment = amount
            for fee in fees:
                if remaining_payment <= 0:
                    break
                if remaining_payment >= fee.balance:
                    remaining_payment -= fee.balance
                    fee.balance = Decimal("0.00")
                else:
                    fee.balance -= remaining_payment
                    remaining_payment = Decimal("0.00")
                fee.payment_date = payment_date
                fee.save(update_fields=["balance", "payment_date"])

            remaining_balance = outstanding_balance - amount
            enrollment.status = "Closed" if remaining_balance <= 0 else "Paid"
            enrollment.save(update_fields=["status"])

            student = enrollment.student
            student.remaining_amount = remaining_balance
            student.status = "Closed" if remaining_balance <= 0 else "Paid"
            student.save(update_fields=["remaining_amount", "status"])

        messages.success(request, f"Payment of ₹{amount:.2f} was recorded.")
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
        c_reg = request.POST.get("c_reg")
        course_name = request.POST.get("course_name")
        duration = request.POST.get("duration")
        course_fee = request.POST.get("course_fee")
        division = request.POST.get("division")

        

        Course.objects.create(
            c_reg=c_reg,
            course_name=course_name,
            duration=duration,
            course_fee=course_fee,
            division=division
        )

        return redirect("course_details")

    return render(request, "add_course.html")



def editstudent(request, student_id):
    student = get_object_or_404(
        Student_details,
        student_id=student_id
    )

    if request.method == "POST":
        student.student_reg=request.POST.get("student_reg")
        student.name = request.POST.get("name")
        student.phone = request.POST.get("phone")
        student.division = request.POST.get("division")

        course_id = request.POST.get("course_id")

        if course_id:
            student.course_id = Course.objects.get(
                course_id=course_id
            )

        student.save()

        print("UPDATED PHONE:", student.phone)

        return redirect("student_details")

    return redirect("student_details")
    

def editcourse(request, course_id):
    course = get_object_or_404(Course, course_id=course_id)

    if request.method == "POST":
        course.c_reg=request.POST.get("c_reg")
        course.course_name = request.POST.get("course_name")
        course.course_fee = request.POST.get("course_fee")
        course.duration = request.POST.get("duration")
        course.division = request.POST.get("division")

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

        students = Student_details.objects.select_related(
            "course_id"
        )

        if query:
            students = students.filter(
                Q(name__istartswith=query) |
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
            student.joining_date =( enrollment.enrollment_date if enrollment else None)

            # Default values
            student.display_installment = "0/" + str(
                student.installment or 0
            )

            student.display_status = "Pending"

            

            if enrollment:

                total_fee = (
                student.course_fee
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
class CourseListView(ListView):

    model = Course
    template_name = "course_details.html"
    context_object_name = "courses"

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()

        courses = Course.objects.annotate(
            student_count=Count(
                "student_details",
                distinct=True
            )
        )

        if query:
            courses = courses.filter(
                course_name__icontains=query
            ) | courses.filter(
                duration__icontains=query
            ) | courses.filter(
                course_fee__icontains=query
            )

        return courses.order_by("course_id")
    def get_context_data(self, **kwargs):
     context = super().get_context_data(**kwargs)

     offer = CourseOffer.objects.first()

     if offer and offer.is_active:
        offer_value = offer.offer_value
        context["offer"] = offer_value
        context["offer_active"] = True
     else:
        offer_value = Decimal("0")
        context["offer"] = None
        context["offer_active"] = False

     for course in context["courses"]:

        discount = (
            course.course_fee * offer_value
        ) / Decimal("100")

        course.discount_amount = discount

        course.final_fee = (
            course.course_fee - discount
        )

     return context
    
    
class FeeListView(ListView):

    model = Payment
    template_name = "fee_details.html"
    context_object_name = "fees"

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "").strip()
        period = self.request.GET.get("period", "").strip()

        payments = Payment.objects.filter(
            enrollment__isnull=False
        ).select_related(
            "enrollment",
            "enrollment__student",
            "enrollment__course"
        )

        if query:
            month_numbers = {
                   "january": 1,
                "february": 2,
                "jan": 1,
                "feb": 2,
                "march": 3,
                "mar": 3,
                "april": 4,
                "apr": 4,
                "may": 5,
                "june": 6,
                "jun": 6,
                "july": 7,
                "jul": 7,
                "august": 8,
                "aug": 8,
                "september": 9,
                "sep": 9,
                "sept": 9,
                "october": 10,
                "oct": 10,
                "november": 11,
                "nov": 11,
                "december": 12,
                "dec": 12,

            }
            search_text = query.lower()

            month = month_numbers.get(search_text)

            if month:
                payments = payments.filter(
                    payment_date__month=month
                )
            else:
                payments = payments.filter(
                    enrollment__student__name__icontains=query
                )

        if status:
            payments = payments.filter(
                enrollment__student__status=status
            )
             
        today = date.today()
        if period == "today":
            payments = payments.filter(
                payment_date=today
            )
        elif period == "7_days":
            seven_days_ago = today - timedelta(days=6)
            payments = payments.filter(
                payment_date__gte=seven_days_ago,
                payment_date__lte=today
            )
        elif period == "this_month":
            payments = payments.filter(
                payment_date__year=date.today().year,
                payment_date__month=date.today().month
            )
        
        elif period == "last_month":
            first_day_this_month = today.replace(day=1)

            last_month_date =first_day_this_month - timedelta(days=1)
            payments = payments.filter(
                payment_date__year=last_month_date.year,
                payment_date__month=last_month_date.month
            )
        elif period == "last_3_weeks":
            three_weeks_ago = today - relativedelta(weeks=3)
            payments = payments.filter(
                payment_date__gte=three_weeks_ago,
                payment_date__lte=today
            )
        elif period == "last_6_months":
            six_months_ago = today - relativedelta(months=6)
            payments = payments.filter(
                payment_date__gte=six_months_ago,
                payment_date__lte=today
            )
        elif period == "custom_date_range":
            start_date = self.request.GET.get("start_date")
            end_date = self.request.GET.get("end_date")

            if start_date and end_date:
                payments = payments.filter(
                    payment_date__range=[start_date, end_date]
                )
        payments = payments.order_by(
            "enrollment_id",
            "payment_date",
            "id"
        )
        payments = list(payments)

        # Calculate balance and due date
        running_paid = {}

        for payment in payments:

            enrollment = payment.enrollment

            # Total course fee
            fee = Fee.objects.filter(
                enrollment=enrollment
            ).first()

            if fee:
                total_fee = fee.total_fee
                base_due_date = fee.due_date

            else:
                if enrollment and enrollment.course:
                    total_fee = enrollment.course.course_fee
                else:
                    total_fee = Decimal("0")

                base_due_date = None

            # Previous paid amount
            previous_paid = running_paid.get(
                enrollment.id,
                Decimal("0")
            )

            # Current payment
            current_paid = previous_paid + payment.payment_amount

            # Balance after this payment
            balance = total_fee - current_paid

            if balance < 0:
                balance = Decimal("0")

            payment.balance = balance

            # Due date
            if payment.payment_type.lower() == "down payment":

                payment.due_date = None

            else:

                installment_number = payment.installment_number

                if base_due_date and installment_number:
                    payment.due_date = (
                        base_due_date
                        + relativedelta(
                            months=installment_number - 1
                        )
                    )
                else:
                    payment.due_date = None

            # Save running total
            running_paid[enrollment.id] = current_paid
        payments.sort(
        key=lambda payment: (
            payment.payment_date or date.min,
            payment.id
        ),
        reverse=True
    )

        return payments
class PaymentDetailView(ListView):
    model = Payment
    template_name = "payment_date.html"
    context_object_name = "payments"

    def get_queryset(self):
        student_id = self.kwargs["student_id"]

        enrollment = Enrollment.objects.filter(
            student_id=student_id
        ).first()

        if not enrollment:
            return Payment.objects.none()

        payments = Payment.objects.filter(
            enrollment=enrollment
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
            context["monthly_installment"] = Decimal("0")
            context["installment_rows"] = []
            return context

        fee = Fee.objects.filter(
            enrollment=enrollment
        ).first()

        # Installment payments മാത്രം
        installment_paid = Payment.objects.filter(
            enrollment=enrollment,
            payment_type__iexact="Installment"
        ).aggregate(
            total=Sum("payment_amount")
        )["total"] or Decimal("0")

        # Down payment Enrollment-ൽ നിന്ന്
        down_payment = enrollment.down_payment or Decimal("0")

        total_paid = down_payment + installment_paid

        # Total fee
        if fee:
            total_fee = fee.total_fee
        else:
            total_fee = enrollment.course.course_fee

        # Balance
        balance = total_fee - total_paid

        if balance < 0:
            balance = Decimal("0")
        is_closed=balance <=Decimal("0")
        # Installment count
        installment_count = enrollment.installment or 0

        # Down payment minus ചെയ്ത ശേഷമുള്ള amount
        remaining_fee = total_fee - down_payment

        # Monthly installment
        if installment_count > 0:
            monthly_installment = (
                remaining_fee / installment_count
            ).quantize(Decimal("0.01"))
        else:
            monthly_installment = Decimal("0")

        # ==========================================
        # DOWN PAYMENT + ALL INSTALLMENTS
        # ==========================================

        installment_rows = []

    

        down_payment_payment = Payment.objects.filter(
            enrollment=enrollment,
            payment_type__iexact="Down Payment"
        ).order_by("payment_date").first()
        installment_rows.append({
            "number": "Down Payment",
            "payment": down_payment_payment,
            "amount": down_payment,
            "due_date": None,
            "payment_date": (down_payment_payment.payment_date if down_payment_payment else None),
            "is_down_payment": True
        })
        installment_payments = list(Payment.objects.filter(
            enrollment=enrollment,
            payment_type__iexact="Installment"
        ).order_by("payment_date", "id"))

        # Installments
        for number in range(1, installment_count + 1):

            if number <= len(installment_payments):
                payment = installment_payments[number - 1]
            else:
                payment = None
            if fee and fee.due_date:
        # Fee-ൽ due date ഉണ്ടെങ്കിൽ അത് ഉപയോഗിക്കുക
             first_due_date = fee.due_date
            else:
        # Fee-ൽ due date ഇല്ലെങ്കിൽ
        # current month-ന്റെ 10th date ഉപയോഗിക്കുക
             today = date.today()
             first_due_date = today.replace(day=10)

        # ഓരോ installment-നും next month
            installment_due_date = (
            first_due_date + relativedelta(months=number - 1)
    )


        #     if fee and fee.due_date:
        #      installment_due_date = (
        #     fee.due_date + relativedelta(months=number - 1)
        #    )
        #     else:
        #      installment_due_date = None


            installment_rows.append({
                "number": number,
                "payment": payment,
                "amount": (
                    payment.payment_amount
                    if payment
                    else Decimal("0")
                ),
                "due_date": installment_due_date,
                "payment_date":( 
                            payment.payment_date  
                            if payment else None),
                "is_down_payment": False,
                "is_closed": is_closed and payment is None,
            })

        # Context
        context["student"] = student
        context["enrollment"] = enrollment
        context["fee"] = fee
        context["paid"] = total_paid
        context["down_payment"] = down_payment
        context["installment_paid"] = installment_paid
        context["balance"] = balance
        context["monthly_installment"] = monthly_installment
        context["installment_rows"] = installment_rows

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
        balance = Fee.objects.filter(
            enrollment=enrollment,
            installment_number__isnull=False,
            balance__gt=0
        ).aggregate(total=Sum("balance"))["total"] or Decimal("0.00")
        data.append({
            "enrollment_id": enrollment.id,
            "course_name": enrollment.course.course_name,
            "balance": str(balance),
        })

    return JsonResponse(data, safe=False)
def search_students(request):
    query = request.GET.get("q", "").strip()

    students = Student_details.objects.filter(
        name__istartswith=query
    ).values("name").distinct()

    return JsonResponse(list(students), safe=False)

def update_offer(request):

    if request.method == "POST":

        offer_value = request.POST.get("offer_value", 0)

        # Checkbox checked ആണെങ്കിൽ "1", അല്ലെങ്കിൽ None
        is_active = request.POST.get("is_active") == "1"

        try:
            offer_value = float(offer_value)

            if offer_value < 0 or offer_value > 100:
                messages.error(
                    request,
                    "Offer must be between 0% and 100%."
                )
                return redirect("course_details")

            offer = CourseOffer.objects.first()

            if offer:
                offer.offer_value = offer_value
                offer.is_active = is_active
                offer.save()

            else:
                CourseOffer.objects.create(
                    offer_value=offer_value,
                    is_active=is_active
                )

            messages.success(
                request,
                "Common offer updated successfully."
            )

        except ValueError:
            messages.error(
                request,
                "Please enter a valid offer."
            )

    return redirect("course_details")
    
