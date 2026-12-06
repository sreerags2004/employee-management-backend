from django.shortcuts import render,redirect
from users.models import *
from django.contrib import messages
from django.core.mail import send_mail
from app.views import *
from django.conf import settings
from django.contrib.auth import authenticate,login,logout
from django.http import JsonResponse
import random
# Create your views here.
def signin(request):
    # if request.method == 'POST':
        # first_name = request.POST.get('first_name')
        # last_name = request.POST.get('last_name')
        # username = request.POST.get('username')
        # password = request.POST.get('pwd')
        # cpassword = request.POST.get('cpwd')
        # if password == cpassword :
        #     if CustomUser.objects.filter(username =username).exists():
        #         messages.warning(request,'Username already exist')
        #         return render(request,'adminsignin.html')
        #     email = request.POST.get('email')
        #     if CustomUser.objects.filter(email =email).exists():
        #         messages.warning(request,'Email already exist')
        #         return render(request,'adminsignin.html')        
        #     user_type = 1
        #     status = 1
        #     admuser = CustomUser.objects.create_user(first_name = first_name, last_name = last_name , username= username ,email= email ,password=password, user_type = user_type , status = status)
        #     admuser.save()
        #     messages.success(request,'Admin created successfully')
        #     return redirect('loginpage')
        # else:
        #     messages.warning(request,'Passwords Missmatch')
        #     return redirect('signin')
    # else:
    return redirect('adminsignin')


        
def devsignin(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        address = request.POST.get('address')
        phone_number = request.POST.get('phonenumber')
        department_id = request.POST.get('department')
        department = Department.objects.get(id=department_id)
        course_completion = request.POST.get('course')
        certification = request.FILES.get('certification')
        email = request.POST.get('email')
        if CustomUser.objects.filter(username =username).exists() or CustomUser.objects.filter(email =email).exists():
            messages.warning(request,'Username or email already exist')
            return redirect(request.META.get('HTTP_REFERER',''))        
        user_type = int(request.POST.get('user_type'))
        if user_type == 2:
            if TeamLead.objects.filter(phone_number = phone_number).exists():
                messages.warning(request,'Phone number already exist')
                return redirect(request.META.get('HTTP_REFERER',''))
            tluser = CustomUser.objects.create_user(first_name = first_name, last_name = last_name , username= username ,email= email ,department = department , user_type = user_type )
            tluser.save()
            tl = TeamLead(user= tluser,address =address, phone_number =phone_number)
            tl.save()
            subject='Regsitration confirmation'
            message='Registration is success ,please wait for admin approval...'
            send_mail(subject,"Hello "+username+' '+message,settings.EMAIL_HOST_USER,{email})
            messages.success(request,'User registration success.Please wait for admin approval..')
            return redirect('loginpage')          
        elif user_type == 3:
            if Developer.objects.filter(phone_number = phone_number).exists():
                messages.warning(request,'Phone number already exist')
                return redirect(request.META.get('HTTP_REFERER',''))
            devuser = CustomUser.objects.create_user(first_name = first_name, last_name = last_name , username= username ,email= email ,department = department, user_type = user_type )
            devuser.save()
            dev = Developer(user= devuser,address =address, phone_number =phone_number,course_completed = course_completion ,certification =certification)
            dev.save()
            subject='Regsitration confirmation'
            message='Registration is success ,please wait for admin approval...'
            send_mail(subject,"Hello "+username+' '+message,settings.EMAIL_HOST_USER,{email})
            messages.success(request,'User registration success.Please wait for admin approval..')
            return redirect ('loginpage')
        else:
            messages.warning(request,'PAssword missmatch')
    else:
        return redirect('devlopsignin')
def loginuser(request):
    username = request.POST.get('username')
    password = request.POST.get('password')
    user = authenticate(username = username, password = password)
    if user is not None:
        if user.status != 1 and user.user_type !=1:   
            messages.warning(request,'You have not been approved by admin')    
            return redirect('loginpage')   
        else:
                if user.user_type ==1 :
                    login(request,user)
                    return redirect('adminhome')
                if user.user_type == 2:
                    login(request,user)
                    return redirect('tlhome')           
                if user.user_type == 3:
                    login(request,user)
                    return redirect('devhome')    
    else:
            messages.warning(request,'Username or Password incorrect')
            return redirect('loginpage')

def logoutuser(request):
    user = request.user
    if user:
        logout(request)
        return redirect('loginpage')
    else:
        return redirect('loginpage')
    
def load_approve_count(request):
    users = CustomUser.objects.filter(status = 0).exclude(is_superuser = 1)
    approve_count = users.count()
    return JsonResponse({'approve_count': approve_count})
    
def approve(request,k):
    user = CustomUser.objects.get(id=k)
    user.status = 1
    pas = str(random.randint(100000,999999))
    user.set_password(pas)
    user.save()
    tu = user.username
    te = user.email
    subject='Admin approved'
    message='username:'+str(tu)+"\n"+'password:'+str(pas)+"\n"+'email:'+str(te)
    send_mail(subject,message,settings.EMAIL_HOST_USER,{user.email})
    messages.info(request,'User approved')
    return redirect('approvals')

def disapprove(request,k):
    user = CustomUser.objects.get(id=k)
    user.status = 2
    user.save()
    subject='Admin Dissaproved'
    message='Your request have been dissaproved by admin'
    send_mail(subject,message,settings.EMAIL_HOST_USER,{user.email})
    return redirect('approvals')

def useredit(request,k):
    user = CustomUser.objects.get(id = k)
    departments = Department.objects.all()
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        usname = request.POST.get('username')
        usmail = request.POST.get('email')
        department_id = request.POST.get('department')
        if department_id:
            department = Department.objects.get(id=department_id)
            user.department = department
        if CustomUser.objects.filter(username = usname).exclude(id = user.id).exists():
            messages.error(request,'Username already exist')
            return render(request,'useredit.html',{'user':user,'departments':departments})
        else:
            user.username = usname
        if CustomUser.objects.filter(email = usmail).exclude(id = user.id).exists():
            messages.error(request,'Email already exist')
            return render(request,'useredit.html',{'user':user,'departments':departments})
        else:
            user.email = usmail
        user.save()
        if user.user_type == 2:
            teamlead = TeamLead.objects.get(user = user)
            teamlead.address = request.POST.get('address')
            phone_number = request.POST.get('phonenumber')
            if TeamLead.objects.filter(phone_number = phone_number).exclude(id = teamlead.id).exists():
                messages.warning(request,'Phone number already exist')
                return redirect(request.META.get('HTTP_REFERER',''))
            teamlead.phone_number = phone_number
            teamlead.save()
            messages.success(request,'user edited')
            return redirect('viewemployees')
        elif user.user_type == 3:
            developer = Developer.objects.get(user = user)
            developer.address = request.POST.get('address')
            phone_number = request.POST.get('phonenumber')
            if Developer.objects.filter(phone_number = phone_number).exclude(id = developer.id).exists():
                messages.warning(request,'Phone number already exist')
                return redirect(request.META.get('HTTP_REFERER',''))
            developer.phone_number = phone_number
            developer.save()
            messages.success(request,'user edited')
            return redirect(request.META.get('HTTP_REFERER',''))
    else:
        return render(request,'useredit.html',{'user':user,'departments':departments})


def editdev(request,k):
    developer = Developer.objects.get(id = k)
    user = CustomUser.objects.get(id = developer.user.id)
    if request.method == 'POST':
        developer.address = request.POST.get('address')
        phone_number = request.POST.get('phonenumber')
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        usname = request.POST.get('username')
        usmail = request.POST.get('email')
        if CustomUser.objects.filter(username = usname).exclude(id = user.id).exists():
            messages.warning(request,'Username already exist')
            return redirect('editdevprofile')
        else:
            user.username = usname
        if CustomUser.objects.filter(email = usmail).exclude(id = user.id).exists():
            messages.warning(request,'Email already exist')
            return redirect('editdevprofile')
        else:
            user.email = usmail
        if Developer.objects.filter(phone_number = phone_number).exists():
            messages.warning(request,'Phone number already exist')
            return redirect(request.META.get('HTTP_REFERER',''))
        user.save()
        developer.save()
        messages.success(request,'profile edited')
        return redirect('editdevprofile')
    
def edit_tl_profile(request,k):
    teamlead = TeamLead.objects.get(id = k)
    user = CustomUser.objects.get(id = teamlead.user.id)
    if request.method == 'POST':
        teamlead.address = request.POST.get('address')
        phone_number = request.POST.get('phonenumber')
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        usname = request.POST.get('username')
        usmail = request.POST.get('email')
        if CustomUser.objects.filter(username = usname).exclude(id = user.id).exists():
            messages.warning(request,'Username already exist')
            return redirect('tlprofile')
        else:
            user.username = usname
        if CustomUser.objects.filter(email = usmail).exclude(id = user.id).exists():
            messages.warning(request,'Email already exist')
            return redirect('tlprofile')
        else:
            user.email = usmail
        if TeamLead.objects.filter(phone_number = phone_number).exists():
            messages.warning(request,'Phone number already exist')
            return redirect(request.META.get('HTTP_REFERER',''))
        teamlead.phone_number = phone_number
        user.save()
        teamlead.save()
        messages.success(request,'details updated')
        return redirect('tlprofile')
    
def deleteuser(request,k):
    user = CustomUser.objects.get(id=k)
    user.delete()
    messages.success(request,'user deleted')
    return redirect('viewemployees')

def promote(request,k):    
        user = CustomUser.objects.get(id = k)
        dev = Developer.objects.get(user=user)
        user.user_type = 2
        user.save()
        tl = TeamLead(user = user, address = dev.address , phone_number = dev.phone_number)
        message1 = f'you have been promoted as Team Lead of {user.department.dpt_name}'
        notification1 = Notification(message = message1, user = user)
        notification1.save()
        messageadm = f'{user.username} has been promoted as Team Lead'
        notifyadm = Notification(message = messageadm ,user = request.user)
        dev.delete()
        tl.save()        
        notifyadm.save()
        messages.success(request,f'{user.username} has been promoted as Team Lead')        
        return redirect('viewemployees')
    
def demote(request,k):
        user = CustomUser.objects.get(id = k)
        tl = TeamLead.objects.get(user = user)
        user.user_type = 3
        user.save()
        dev = Developer(user = user, address = tl.address , phone_number = tl.phone_number)
        message2 = f'you have been Assigned as Developer of {user.department.dpt_name}'
        notification2 = Notification(message = message2, user = user)
        notification2.save()
        messageadm = f'{user.username} has been demoted as Developer'
        notifyadm = Notification(message = messageadm ,user = request.user)
        notifyadm.save()
        messages.success(request,f'{user.username} has been demoted as Developer')
        tl.delete()
        dev.save()
        return redirect('viewemployees')

def resetpassword(request):
    if request.method == 'POST':
        old_pwd = request.POST.get('opwd')
        user_d = request.user
        user = authenticate( username = user_d.username,password = old_pwd )
        if user:
            npwd = request.POST.get('pwd')
            user.set_password(npwd)
            user.save()
            messages.success(request,'Password updated')
            return redirect(request.META.get('HTTP_REFERER','loginpage'))
        else:
            messages.error(request,'current password incorrect')
            return redirect(request.META.get('HTTP_REFERER','loginpage'))
    else:
        return render(request,'devresetpassword.html')
    
def delete_notification(request,k):
    notif = Notification.objects.get(id = k)
    notif.delete()
    return JsonResponse({'status':'success'})