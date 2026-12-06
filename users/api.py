import random
from typing import Optional
from django.conf import settings
from django.contrib.auth import authenticate
from django.core.mail import send_mail
from ninja import Router, Form, File
from ninja.files import UploadedFile
from employeemanagement.auth import jwt_auth, create_tokens_for_user, decode_token
from users.models import CustomUser, Department, TeamLead, Developer
from projects.models import Notification
from users.schemas import (
    MessageSchema,
    LoginIn,
    TokenResponse,
    RefreshTokenIn,
    RefreshTokenOut,
    ApproveCountOut,
    DepartmentOut,
    UserDetailOut,
    UserEditGetOut,
    UserEditIn,
    ProfileEditIn,
    ResetPasswordIn,
    StatusOut,
)

router = Router()


@router.get('/signin', response=MessageSchema)
def signin(request):
    return {'status': 'redirect', 'message': 'Redirect to adminsignin', 'redirect_to': 'adminsignin'}


@router.post('/devsignin', response={200: MessageSchema, 400: MessageSchema})
def devsignin(
    request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    username: str = Form(...),
    address: str = Form(...),
    phonenumber: str = Form(...),
    department: int = Form(...),
    email: str = Form(...),
    user_type: int = Form(...),
    course: Optional[str] = Form(None),
    certification: Optional[UploadedFile] = File(None),
):
    department_obj = Department.objects.get(id=department)
    if CustomUser.objects.filter(username=username).exists() or CustomUser.objects.filter(email=email).exists():
        return 400, {'status': 'warning', 'message': 'Username or email already exist'}
    if user_type == 2:
        if TeamLead.objects.filter(phone_number=phonenumber).exists():
            return 400, {'status': 'warning', 'message': 'Phone number already exist'}
        tluser = CustomUser.objects.create_user(
            first_name=first_name,
            last_name=last_name,
            username=username,
            email=email,
            department=department_obj,
            user_type=user_type,
        )
        tluser.save()
        tl = TeamLead(user=tluser, address=address, phone_number=phonenumber)
        tl.save()
        subject = 'Regsitration confirmation'
        message = 'Registration is success ,please wait for admin approval...'
        send_mail(subject, 'Hello ' + username + ' ' + message, settings.EMAIL_HOST_USER, [email])
        return 200, {
            'status': 'success',
            'message': 'User registration success.Please wait for admin approval..',
            'redirect_to': 'loginpage',
        }
    elif user_type == 3:
        if Developer.objects.filter(phone_number=phonenumber).exists():
            return 400, {'status': 'warning', 'message': 'Phone number already exist'}
        devuser = CustomUser.objects.create_user(
            first_name=first_name,
            last_name=last_name,
            username=username,
            email=email,
            department=department_obj,
            user_type=user_type,
        )
        devuser.save()
        dev = Developer(
            user=devuser,
            address=address,
            phone_number=phonenumber,
            course_completed=course,
            certification=certification,
        )
        dev.save()
        subject = 'Regsitration confirmation'
        message = 'Registration is success ,please wait for admin approval...'
        send_mail(subject, 'Hello ' + username + ' ' + message, settings.EMAIL_HOST_USER, {email})
        return 200, {
            'status': 'success',
            'message': 'User registration success.Please wait for admin approval..',
            'redirect_to': 'loginpage',
        }
    else:
        return 400, {'status': 'warning', 'message': 'PAssword missmatch'}


@router.post('/loginuser', response={200: TokenResponse, 401: MessageSchema, 403: MessageSchema})
def loginuser(request, payload: LoginIn):
    user = authenticate(username=payload.username, password=payload.password)
    if user is not None:
        if user.status != 1 and user.user_type != 1:
            return 403, {
                'status': 'warning',
                'message': 'You have not been approved by admin',
                'redirect_to': 'loginpage',
            }
        tokens = create_tokens_for_user(user)
        redirect_target = 'loginpage'
        if user.user_type == 1:
            redirect_target = 'adminhome'
        elif user.user_type == 2:
            redirect_target = 'tlhome'
        elif user.user_type == 3:
            redirect_target = 'devhome'
        return 200, {
            'status': 'success',
            'access': tokens['access'],
            'refresh': tokens['refresh'],
            'user_id': user.id,
            'username': user.username,
            'user_type': user.user_type,
            'is_superuser': user.is_superuser,
            'redirect_to': redirect_target,
        }
    else:
        return 401, {
            'status': 'warning',
            'message': 'Username or Password incorrect',
            'redirect_to': 'loginpage',
        }


@router.post('/refresh', response={200: RefreshTokenOut, 401: MessageSchema})
def refresh_token(request, payload: RefreshTokenIn):
    decoded = decode_token(payload.refresh)
    if not decoded or decoded.get('type') != 'refresh':
        return 401, {'status': 'error', 'message': 'Invalid or expired refresh token'}
    try:
        user = CustomUser.objects.get(id=decoded.get('user_id'))
    except CustomUser.DoesNotExist:
        return 401, {'status': 'error', 'message': 'User not found'}
    tokens = create_tokens_for_user(user)
    return 200, {'access': tokens['access']}


@router.post('/logoutuser', auth=jwt_auth, response=MessageSchema)
def logoutuser(request):
    return {'status': 'success', 'message': 'Logged out successfully', 'redirect_to': 'loginpage'}


@router.get('/load_approve_count', auth=jwt_auth, response=ApproveCountOut)
def load_approve_count(request):
    users = CustomUser.objects.filter(status=0).exclude(is_superuser=1)
    approve_count = users.count()
    return {'approve_count': approve_count}


@router.post('/approve/{k}', auth=jwt_auth, response=MessageSchema)
def approve(request, k: int):
    user = CustomUser.objects.get(id=k)
    user.status = 1
    pas = str(random.randint(100000, 999999))
    user.set_password(pas)
    user.save()
    tu = user.username
    te = user.email
    subject = 'Admin approved'
    message = 'username:' + str(tu) + '\n' + 'password:' + str(pas) + '\n' + 'email:' + str(te)
    send_mail(subject, message, settings.EMAIL_HOST_USER, [user.email])
    return {'status': 'info', 'message': 'User approved', 'redirect_to': 'approvals'}


@router.post('/disapprove/{k}', auth=jwt_auth, response=MessageSchema)
def disapprove(request, k: int):
    user = CustomUser.objects.get(id=k)
    user.status = 2
    user.save()
    subject = 'Admin Dissaproved'
    message = 'Your request have been dissaproved by admin'
    send_mail(subject, message, settings.EMAIL_HOST_USER, {user.email})
    return {'status': 'info', 'message': 'User disapproved', 'redirect_to': 'approvals'}


@router.get('/useredit/{k}', auth=jwt_auth, response=UserEditGetOut)
def get_useredit(request, k: int):
    user = CustomUser.objects.get(id=k)
    departments = Department.objects.all()
    address = None
    phone_number = None
    if user.user_type == 2:
        tl = TeamLead.objects.get(user=user)
        address = tl.address
        phone_number = tl.phone_number
    elif user.user_type == 3:
        dev = Developer.objects.get(user=user)
        address = dev.address
        phone_number = dev.phone_number
    return {
        'user': {
            'id': user.id,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'username': user.username,
            'email': user.email,
            'user_type': user.user_type,
            'status': user.status,
            'department_id': user.department.id if user.department else None,
            'department_name': user.department.dpt_name if user.department else None,
            'address': address,
            'phone_number': phone_number,
        },
        'departments': [{'id': d.id, 'dpt_name': d.dpt_name} for d in departments],
    }


@router.post('/useredit/{k}', auth=jwt_auth, response={200: MessageSchema, 400: MessageSchema})
def post_useredit(request, k: int, payload: UserEditIn):
    user = CustomUser.objects.get(id=k)
    user.first_name = payload.first_name
    user.last_name = payload.last_name
    usname = payload.username
    usmail = payload.email
    department_id = payload.department
    if department_id:
        department = Department.objects.get(id=department_id)
        user.department = department
    if CustomUser.objects.filter(username=usname).exclude(id=user.id).exists():
        return 400, {'status': 'error', 'message': 'Username already exist'}
    else:
        user.username = usname
    if CustomUser.objects.filter(email=usmail).exclude(id=user.id).exists():
        return 400, {'status': 'error', 'message': 'Email already exist'}
    else:
        user.email = usmail
    user.save()
    if user.user_type == 2:
        teamlead = TeamLead.objects.get(user=user)
        teamlead.address = payload.address
        phone_number = payload.phonenumber
        if TeamLead.objects.filter(phone_number=phone_number).exclude(id=teamlead.id).exists():
            return 400, {'status': 'warning', 'message': 'Phone number already exist'}
        teamlead.phone_number = phone_number
        teamlead.save()
        return 200, {'status': 'success', 'message': 'user edited', 'redirect_to': 'viewemployees'}
    elif user.user_type == 3:
        developer = Developer.objects.get(user=user)
        developer.address = payload.address
        phone_number = payload.phonenumber
        if Developer.objects.filter(phone_number=phone_number).exclude(id=developer.id).exists():
            return 400, {'status': 'warning', 'message': 'Phone number already exist'}
        developer.phone_number = phone_number
        developer.save()
        return 200, {'status': 'success', 'message': 'user edited'}
    return 200, {'status': 'success', 'message': 'user edited'}


@router.post('/editdev/{k}', auth=jwt_auth, response={200: MessageSchema, 400: MessageSchema})
def editdev(request, k: int, payload: ProfileEditIn):
    developer = Developer.objects.get(id=k)
    user = CustomUser.objects.get(id=developer.user.id)
    developer.address = payload.address
    phone_number = payload.phonenumber
    user.first_name = payload.first_name
    user.last_name = payload.last_name
    usname = payload.username
    usmail = payload.email
    if CustomUser.objects.filter(username=usname).exclude(id=user.id).exists():
        return 400, {'status': 'warning', 'message': 'Username already exist', 'redirect_to': 'editdevprofile'}
    else:
        user.username = usname
    if CustomUser.objects.filter(email=usmail).exclude(id=user.id).exists():
        return 400, {'status': 'warning', 'message': 'Email already exist', 'redirect_to': 'editdevprofile'}
    else:
        user.email = usmail
    if Developer.objects.filter(phone_number=phone_number).exists():
        return 400, {'status': 'warning', 'message': 'Phone number already exist'}
    user.save()
    developer.save()
    return 200, {'status': 'success', 'message': 'profile edited', 'redirect_to': 'editdevprofile'}


@router.post('/edit_tl_profile/{k}', auth=jwt_auth, response={200: MessageSchema, 400: MessageSchema})
def edit_tl_profile(request, k: int, payload: ProfileEditIn):
    teamlead = TeamLead.objects.get(id=k)
    user = CustomUser.objects.get(id=teamlead.user.id)
    teamlead.address = payload.address
    phone_number = payload.phonenumber
    user.first_name = payload.first_name
    user.last_name = payload.last_name
    usname = payload.username
    usmail = payload.email
    if CustomUser.objects.filter(username=usname).exclude(id=user.id).exists():
        return 400, {'status': 'warning', 'message': 'Username already exist', 'redirect_to': 'tlprofile'}
    else:
        user.username = usname
    if CustomUser.objects.filter(email=usmail).exclude(id=user.id).exists():
        return 400, {'status': 'warning', 'message': 'Email already exist', 'redirect_to': 'tlprofile'}
    else:
        user.email = usmail
    if TeamLead.objects.filter(phone_number=phone_number).exists():
        return 400, {'status': 'warning', 'message': 'Phone number already exist'}
    teamlead.phone_number = phone_number
    user.save()
    teamlead.save()
    return 200, {'status': 'success', 'message': 'details updated', 'redirect_to': 'tlprofile'}


@router.delete('/deleteuser/{k}', auth=jwt_auth, response=MessageSchema)
def deleteuser(request, k: int):
    user = CustomUser.objects.get(id=k)
    user.delete()
    return {'status': 'success', 'message': 'user deleted', 'redirect_to': 'viewemployees'}


@router.post('/promote/{k}', auth=jwt_auth, response=MessageSchema)
def promote(request, k: int):
    user = CustomUser.objects.get(id=k)
    dev = Developer.objects.get(user=user)
    user.user_type = 2
    user.save()
    tl = TeamLead(user=user, address=dev.address, phone_number=dev.phone_number)
    message1 = f'you have been promoted as Team Lead of {user.department.dpt_name}'
    notification1 = Notification(message=message1, user=user)
    notification1.save()
    messageadm = f'{user.username} has been promoted as Team Lead'
    notifyadm = Notification(message=messageadm, user=request.user)
    dev.delete()
    tl.save()
    notifyadm.save()
    return {
        'status': 'success',
        'message': f'{user.username} has been promoted as Team Lead',
        'redirect_to': 'viewemployees',
    }


@router.post('/demote/{k}', auth=jwt_auth, response=MessageSchema)
def demote(request, k: int):
    user = CustomUser.objects.get(id=k)
    tl = TeamLead.objects.get(user=user)
    user.user_type = 3
    user.save()
    dev = Developer(user=user, address=tl.address, phone_number=tl.phone_number)
    message2 = f'you have been Assigned as Developer of {user.department.dpt_name}'
    notification2 = Notification(message=message2, user=user)
    notification2.save()
    messageadm = f'{user.username} has been demoted as Developer'
    notifyadm = Notification(message=messageadm, user=request.user)
    notifyadm.save()
    tl.delete()
    dev.save()
    return {
        'status': 'success',
        'message': f'{user.username} has been demoted as Developer',
        'redirect_to': 'viewemployees',
    }


@router.get('/resetpassword', auth=jwt_auth, response=MessageSchema)
def get_resetpassword(request):
    return {'status': 'ok', 'message': 'Provide opwd and pwd to reset password'}


@router.post('/resetpassword', auth=jwt_auth, response={200: MessageSchema, 400: MessageSchema})
def post_resetpassword(request, payload: ResetPasswordIn):
    old_pwd = payload.opwd
    user_d = request.user
    user = authenticate(username=user_d.username, password=old_pwd)
    if user:
        npwd = payload.pwd
        user.set_password(npwd)
        user.save()
        return 200, {'status': 'success', 'message': 'Password updated'}
    else:
        return 400, {'status': 'error', 'message': 'current password incorrect'}


@router.delete('/delete_notification/{k}', auth=jwt_auth, response=StatusOut)
def delete_notification(request, k: int):
    notif = Notification.objects.get(id=k)
    notif.delete()
    return {'status': 'success'}