from django.shortcuts import render

# Create your views here.
def one(req):
    return render(req,'webapp.html')

def home(req):
    return render(req,"home.html")
def student(req):
    return render(req,"student.html")
def course(req):
    return render(req,"course.html")
def fee(req):
    return render(req,"fee.html")

def form(req):
    return render(req,"add_student.html")