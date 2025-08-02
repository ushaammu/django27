from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.management.commands.createsuperuser import PASSWORD_FIELD
from accounts.models import CustomUser, Student

# import logging
# logger=logging.getLogger(__name__)

# Create your views here.
@login_required                                #predefined decorator
def home(request):
    user=request.user
    return render(request, 'home.html')


def user_login(request):

    if request.method == 'POST':                        # decorator concept,,if if username and passwrd crt then only redirecting of login pg
        username=request.POST.get('username')
        password=request.POST.get('password')

        user=authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.error(request, 'login sucessfull')
            return redirect('home')

        else:
            messages.error(request, 'username and password not matched')
            #messages.error
    return render(request,'login.html') #redirect to login pg


def register(request): #get request through url redirecting 3usages(2dynamic)
    if request.method=="POST":
        username = request.POST.get('username') #reading username and password
        email = request.POST.get('email')
        password1=request.POST.get('password1')  #reading username and password
        password2=request.POST.get('password2')

        if password1 == password2:
            if CustomUser.objects.filter(email=email).exists():
                messages.error(request,'Username already exists.please try another.')
                return render(request,'register.html')
            else:
                user=CustomUser.objects.create(username=username,
                                               email=email,
                                               password=make_password(password1),
                                               role='sales')
                return redirect('login')
            # user = CustomUser.objects.create_superuser(username=username, password=password1)
            # user.save()
            #return redirect('login')
        else:

            messages.error(request,'password not matched')
    return render(request,'register.html')


def user_logout(request):
    logout(request)
    messages.error(request,'logoutsuccessfull')
    return redirect('login')


def employee_list(request):
    employees=CustomUser.objects.all().values()
    return render(request,'employee_list.html',{'employees':employees})


def student_list(request):
    #student_data = Student.objects.all().values()
    user=request.user
    if user.role=='admin':
       student_data=Student.objects.select_related('added_by').all()
    else:
        student_data = Student.objects.select_related('added_by').select_related('added_by').filter(added_by=user).all()
    return render(request,'student_list.html',{"studentdata":student_data})


@login_required
def add_new_student(request):
    if request.method == 'POST':
        # ✅ Decide the coordinator first
        if request.user.role == 'admin':
            added_by_id = request.POST.get('added_by')
            added_by = CustomUser.objects.get(id=added_by_id)
        else:
            added_by = request.user

        # ✅ Common form fields for both roles
        name = request.POST.get('name')
        email = request.POST.get('email')
        age = request.POST.get('age')
        place = request.POST.get('place')
        gender = request.POST.get('gender')
        skillset_list = request.POST.getlist('skillset')
        skillset = ",".join(skillset_list)
        state = request.POST.get('state')

        # 💥 Check if email already exists
        if Student.objects.filter(email=email).exists():
            messages.error(request, "Email already exists. Please use a different one.")
            users = CustomUser.objects.all() if request.user.role == 'admin' else [request.user]
            invalid_email=False,
            return render(request, 'add_student.html', {
                "users": users,
                # "skills": skillset_list,
                # "student": {
                #     "name": name, "email": email, "age": age,
                #     "place": place, "gender": gender, "state": state
               # }
            })

        # ✅ Create the student
        Student.objects.create(
            added_by=added_by,
            name=name,
            email=email,
            age=age,
            place=place,
            gender=gender,
            skillset=skillset,
            state=state
        )

        return redirect('student_list')

    # ✅ Provide users list to the template
    users = CustomUser.objects.all() if request.user.role == 'admin' else {request.user}
    return render(request, 'add_student.html', {'users': users})

@login_required
def update_student(request,id):
    student=get_object_or_404(Student,id=id)
    users=CustomUser.objects.all()
    if request.method=='POST':
        email = request.POST.get('email')
        if Student.objects.exclude(id=id).filter(email=email).exists():
            skills=student.skillset.split(',') if student.skillset else []
            return render(request,'add_student.html',{"users": users,
                                                      "invalid_email":True,
                                                      "student":student,
                                                     "skills":skills
                                                })

        student.name = request.POST.get('name')
        student.email = email
        student.age = request.POST.get('age')
        student.place = request.POST.get('place')
        student.gender = request.POST.get('gender')
        skillset_list = request.POST.getlist('skillset')
        student.skillset = ",".join(skillset_list)
        student.state = request.POST.get('state')
        added_by_id = request.POST.get('added_by')
        student.added_by = CustomUser.objects.get(id=added_by_id)
        student.save()
        return redirect('student_list')
    skills = student.skillset.split(',') if student.skillset else []

    return render(request, 'add_student.html', {"users": users,
                                                "student":student,
                                                'skills':skills})



def delete_student(request,id):
    student_data=Student.objects.get(id=id)
    student_data.delete()
    return redirect('student_list')