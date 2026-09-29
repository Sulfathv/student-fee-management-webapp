from django.db import models

# Create your models here.

class Course(models.Model):
    course_id = models.AutoField(primary_key=True)
    course_name = models.CharField(max_length=100)
    duration = models.IntegerField()
    course_fee = models.DecimalField(max_digits=10, decimal_places=2)
    division = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return self.course_name
class Student_details(models.Model):
    student_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    course_id = models.ForeignKey(Course, on_delete=models.CASCADE, null=True, blank=True)
    down_payment = models.DecimalField(
            max_digits=10,
            decimal_places=2,
            default=0
        )
    
    installment= models.IntegerField(default=0)
    division = models.CharField(max_length=10, null=True, blank=True)
    status = models.CharField(max_length=20,default="pending")

    def __str__(self):
        return self.name
class Fee(models.Model):
    fee_id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Student_details, on_delete=models.CASCADE)
    course_id = models.ForeignKey(Course, on_delete=models.CASCADE)
    total_fee = models.DecimalField(max_digits=10, decimal_places=2)
    due_date=models.DateField(null=True,blank=True)
    payment_date = models.DateField(null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    balance = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return str(self.fee_id)
    
class Payment(models.Model):
    student_id = models.ForeignKey(Student_details, on_delete=models.CASCADE,related_name="payments")
    payment_date = models.DateField()
    payment_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_type = models.CharField(
        max_length=20,
        default="Installment"
    )
    installment_number = models.IntegerField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Payment for {self.student_id.name} on {self.payment_date}"
    
