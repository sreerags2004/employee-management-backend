from typing import Optional
from ninja import Router, Form
from employeemanagement.auth import jwt_auth, admin_jwt_auth
from users.models import Department, CustomUser, Developer, TeamLead
from projects.models import Project, Notification, TeamleadDevRel, Module, Progress
from app.schemas import (
    PageInfoOut,
    ApprovalListOut,
    EditDevProfileOut,
    ViewEmployeesOut,
    AdminProjectPageOut,
    ViewProjectsOut,
    DevAssignPageOut,
    ToggleDptIn,
    ToggleDptOut,
    NotificationListOut,
    CountOut,
    TlProfileOut,
    ModuleAssignPageOut,
    MessageOut,
    ModuleListOut,
    UserSummaryOut,
    ProgressListOut,
    AdminProgressFilterOut,
)

router = Router()


def _serialize_user(user: CustomUser) -> dict:
    return {
        'id': user.id,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'email': user.email,
        'user_type': user.user_type,
        'status': user.status,
        'department_id': user.department.id if user.department else None,
        'department_name': user.department.dpt_name if user.department else None,
    }


def _serialize_project(project: Project) -> dict:
    return {
        'id': project.id,
        'project_name': project.project_name,
        'description': project.description,
        'requirement': project.requirement.url if project.requirement else None,
        'client_name': project.client_name,
        'client_detail': project.client_detail,
        'teamlead_id': project.teamlead.id if project.teamlead else None,
        'teamlead_name': f'{project.teamlead.user.first_name} {project.teamlead.user.last_name}' if project.teamlead else None,
        'startdate': project.startdate,
        'enddate': project.enddate,
        'status': project.status,
    }


def _serialize_module(module: Module) -> dict:
    return {
        'id': module.id,
        'module_name': module.module_name,
        'developer_id': module.developer.id if module.developer else None,
        'developer_name': f'{module.developer.user.first_name} {module.developer.user.last_name}' if module.developer else None,
        'description': module.description,
        'requirement': module.requirement.url if module.requirement else None,
        'project_id': module.project.id,
        'project_name': module.project.project_name,
        'startdate': module.startdate,
        'enddate': module.enddate,
        'status': module.status,
    }


def _serialize_progress(progress: Progress) -> dict:
    return {
        'id': progress.id,
        'project_id': progress.project.id if progress.project else None,
        'project_name': progress.project.project_name if progress.project else None,
        'module_id': progress.module.id if progress.module else None,
        'module_name': progress.module.module_name if progress.module else None,
        'submit_date': progress.submit_date,
        'submit_progress': progress.submit_progress.url if progress.submit_progress else None,
        'user_id': progress.user.id,
        'username': progress.user.username,
        'submit_description': progress.submit_description,
        'status': progress.status,
    }


def _serialize_tl_item(tl: TeamLead) -> dict:
    return {
        'id': tl.id,
        'user_id': tl.user.id,
        'first_name': tl.user.first_name,
        'last_name': tl.user.last_name,
        'username': tl.user.username,
        'department_name': tl.user.department.dpt_name if tl.user.department else None,
    }


@router.get('/', response=PageInfoOut)
def landingpage(request):
    return {'page': 'landingpage'}


@router.get('/about', response=PageInfoOut)
def about(request):
    return {'page': 'about'}


@router.get('/loginpage', response=PageInfoOut)
def loginpage(request):
    return {'page': 'loginpage'}


@router.get('/signuppage', response=PageInfoOut)
def signuppage(request):
    departments = Department.objects.all()
    return {
        'page': 'signup',
        'departments': [{'id': d.id, 'dpt_name': d.dpt_name} for d in departments],
    }


@router.get('/devlopsignin', response=PageInfoOut)
def devsignin(request):
    departments = Department.objects.all()
    return {
        'page': 'devsignin',
        'departments': [{'id': d.id, 'dpt_name': d.dpt_name} for d in departments],
    }


@router.get('/adminsignin', response=PageInfoOut)
def adminsignin(request):
    departments = Department.objects.all()
    return {
        'page': 'adminsignin',
        'departments': [{'id': d.id, 'dpt_name': d.dpt_name} for d in departments],
    }


@router.get('/teamlsignin', response=PageInfoOut)
def tlsignin(request):
    departments = Department.objects.all()
    return {
        'page': 'tlsignin',
        'departments': [{'id': d.id, 'dpt_name': d.dpt_name} for d in departments],
    }


@router.get('/adminhome', auth=admin_jwt_auth, response=PageInfoOut)
def adminhome(request):
    return {'page': 'adminhome'}


@router.get('/tlhome', auth=jwt_auth, response=PageInfoOut)
def tlhome(request):
    return {'page': 'tlhome'}


@router.get('/devhome', auth=jwt_auth, response=UserSummaryOut)
def devhome(request):
    user = request.user
    return _serialize_user(user)


@router.get('/approvals', auth=admin_jwt_auth, response=ApprovalListOut)
def approval(request):
    users = CustomUser.objects.all().exclude(is_superuser=1)
    return {'users': [_serialize_user(u) for u in users]}


@router.get('/editdevprofile', auth=jwt_auth, response=EditDevProfileOut)
def editdevprofile(request):
    user = request.user
    developer = Developer.objects.get(user=user)
    return {
        'developer': {
            'id': developer.id,
            'user_id': developer.user.id,
            'phone_number': developer.phone_number,
            'course_completed': developer.course_completed,
            'certification': developer.certification.url if developer.certification else None,
            'address': developer.address,
        },
        'user': _serialize_user(user),
    }


@router.get('/viewemployees', auth=admin_jwt_auth, response=ViewEmployeesOut)
def viewemployees(request):
    teamleads = TeamLead.objects.filter().select_related('user').all()
    developers = Developer.objects.select_related('user').all()
    users = []
    for tl in teamleads:
        if tl.user.status == 1:
            users.append({
                'id': tl.user.id,
                'name': f'{tl.user.first_name}  {tl.user.last_name}',
                'role': 'Team Lead',
                'department': tl.user.department.dpt_name,
                'phonenumber': tl.phone_number,
                'email': tl.user.email,
            })
    for dev in developers:
        if dev.user.status == 1:
            users.append({
                'id': dev.user.id,
                'name': f'{dev.user.first_name}  {dev.user.last_name}',
                'role': 'Developer',
                'department': dev.user.department.dpt_name,
                'phonenumber': dev.phone_number,
                'email': dev.user.email,
            })
    return {'users': users}


@router.get('/adminuseradd', auth=admin_jwt_auth, response=PageInfoOut)
def adminuseradd(request):
    departments = Department.objects.all()
    return {
        'page': 'adminuseradd',
        'departments': [{'id': d.id, 'dpt_name': d.dpt_name} for d in departments],
    }


@router.get('/adminproject', auth=admin_jwt_auth, response=AdminProjectPageOut)
def adminproject(request):
    teamleads = TeamLead.objects.all()
    return {'teamleads': [_serialize_tl_item(tl) for tl in teamleads]}


@router.get('/viewprojects', auth=admin_jwt_auth, response=ViewProjectsOut)
def viewprojects(request):
    projects = Project.objects.all()
    return {'projects': [_serialize_project(p) for p in projects]}


@router.get('/devassignpage', auth=admin_jwt_auth, response=DevAssignPageOut)
def devassignpage(request):
    teamleads = TeamLead.objects.all()
    departments = Department.objects.all()
    return {
        'teamleads': [_serialize_tl_item(tl) for tl in teamleads],
        'departments': [{'id': d.id, 'dpt_name': d.dpt_name} for d in departments],
    }


@router.post('/toggledpt', auth=jwt_auth, response=ToggleDptOut)
def toggledpt(request, department_id: int = Form(...)):
    dpt = Department.objects.get(id=department_id)
    tdevrel = TeamleadDevRel.objects.filter(department=dpt).values_list('developer__user_id', flat=True)
    tls = CustomUser.objects.filter(department=dpt, user_type=2, status=1)
    devs = CustomUser.objects.filter(department=dpt, user_type=3, status=1)
    tl = [
        {
            'id': t.id,
            'first_name': t.first_name,
            'last_name': t.last_name,
        }
        for t in tls
    ]
    dev = [
        {
            'id': d.id,
            'first_name': d.first_name,
            'last_name': d.last_name,
        }
        for d in devs
    ]
    return {'teamleads': tl, 'developers': dev}


@router.get('/tlnotificationpage', auth=jwt_auth, response=NotificationListOut)
def tlnotificationpage(request):
    user = request.user
    notifications = Notification.objects.filter(user=user).order_by('-created_at')
    result = []
    for notification in notifications:
        if notification.is_read == False:
            notification.is_read = True
            notification.save()
        result.append({
            'id': notification.id,
            'user_id': notification.user.id,
            'message': notification.message,
            'created_at': notification.created_at,
            'is_read': notification.is_read,
        })
    return {'notifications': result}


@router.get('/adminnotificationpage', auth=jwt_auth, response=NotificationListOut)
def adminnotificationpage(request):
    user = request.user
    notifications = Notification.objects.filter(user=user).order_by('-created_at')
    result = []
    for notification in notifications:
        if notification.is_read == False:
            notification.is_read = True
            notification.save()
        result.append({
            'id': notification.id,
            'user_id': notification.user.id,
            'message': notification.message,
            'created_at': notification.created_at,
            'is_read': notification.is_read,
        })
    return {'notifications': result}


@router.get('/load_notif_count', auth=jwt_auth, response=CountOut)
def load_notif_count(request):
    user = request.user
    notf_count = Notification.objects.filter(user=user, is_read=False).count()
    return {'count': notf_count}


@router.get('/tlprojects', auth=jwt_auth, response=ViewProjectsOut)
def tlprojects(request):
    user = request.user
    teamlead = TeamLead.objects.get(user=user)
    projects = Project.objects.filter(teamlead=teamlead)
    return {'projects': [_serialize_project(p) for p in projects]}


@router.get('/tlprofile', auth=jwt_auth, response=TlProfileOut)
def tlprofile(request):
    user = request.user
    teamlead = TeamLead.objects.get(user=user)
    return {
        'teamlead': {
            'id': teamlead.id,
            'user_id': teamlead.user.id,
            'phone_number': teamlead.phone_number,
            'address': teamlead.address,
        },
        'user': _serialize_user(user),
    }


@router.get('/load_as_prj_count', auth=jwt_auth, response=CountOut)
def load_as_prj_count(request):
    user = request.user
    teamlead = TeamLead.objects.get(user=user)
    projects = Project.objects.filter(teamlead=teamlead).exclude(status='completed').count()
    return {'count': projects}


@router.get('/moduleassignpage', auth=jwt_auth, response=ModuleAssignPageOut)
def moduleassignpage(request):
    user = request.user
    teamlead = TeamLead.objects.get(user=user)
    projects = Project.objects.filter(teamlead=teamlead, status='in_progress')
    tldevrel = TeamleadDevRel.objects.filter(teamlead=teamlead).values_list('developer_id', flat=True)
    developers = Developer.objects.filter(id__in=tldevrel)
    return {
        'projects': [_serialize_project(p) for p in projects],
        'developers': [
            {
                'id': d.id,
                'user_id': d.user.id,
                'first_name': d.user.first_name,
                'last_name': d.user.last_name,
                'username': d.user.username,
            }
            for d in developers
        ],
    }


@router.delete('/deleteprogress/{k}', auth=jwt_auth, response=MessageOut)
def deleteprogress(request, k: int):
    progress = Progress.objects.get(id=k)
    progress.delete()
    return {'status': 'success', 'message': 'progress deleted'}


@router.get('/tldev', auth=jwt_auth, response=ModuleListOut)
def tldev(request):
    tl = TeamLead.objects.get(user=request.user)
    prj_ids = Project.objects.filter(teamlead=tl).values_list('id', flat=True)
    modules = Module.objects.filter(project__id__in=prj_ids)
    return {'modules': [_serialize_module(m) for m in modules]}


@router.get('/tlprogress', auth=jwt_auth, response=ProgressListOut)
def tlprogress(request):
    user = request.user
    progresses = Progress.objects.filter(user=user)
    return {'progresses': [_serialize_progress(p) for p in progresses]}


@router.get('/devnotificationpage', auth=jwt_auth, response=NotificationListOut)
def devnotificationpage(request):
    user = request.user
    notifications = Notification.objects.filter(user=user).order_by('-created_at')
    result = []
    for notification in notifications:
        if notification.is_read == False:
            notification.is_read = True
            notification.save()
        result.append({
            'id': notification.id,
            'user_id': notification.user.id,
            'message': notification.message,
            'created_at': notification.created_at,
            'is_read': notification.is_read,
        })
    return {'notifications': result}


@router.get('/devprofile', auth=jwt_auth, response=UserSummaryOut)
def devprofile(request):
    user = request.user
    return _serialize_user(user)


@router.get('/devmodule', auth=jwt_auth, response=ModuleListOut)
def devmodule(request):
    user = request.user
    developer = Developer.objects.get(user=user)
    modules = Module.objects.filter(developer=developer)
    return {'modules': [_serialize_module(m) for m in modules]}


@router.get('/load_as_module_count', auth=jwt_auth, response=CountOut)
def load_as_module_count(request):
    user = request.user
    developer = Developer.objects.get(user=user)
    count = Module.objects.filter(developer=developer).exclude(status='completed').count()
    return {'count': count}


@router.get('/viewdevprogress', auth=jwt_auth, response=ProgressListOut)
def viewdevprogress(request):
    progresses = Progress.objects.filter(user=request.user)
    return {'progresses': [_serialize_progress(p) for p in progresses]}


@router.get('/viewtldevprogresses', auth=jwt_auth, response=ProgressListOut)
def viewtldevprogresses(request):
    teamlead = TeamLead.objects.get(user=request.user)
    tl_devs = TeamleadDevRel.objects.filter(teamlead=teamlead).values_list('developer__id', flat=True)
    developers = Developer.objects.filter(id__in=tl_devs).values_list('user_id', flat=True)
    users_list = CustomUser.objects.filter(id__in=developers).values_list('id', flat=True)
    users = CustomUser.objects.filter(id__in=developers)
    progresses = Progress.objects.filter(user__id__in=users_list)
    return {'progresses': [_serialize_progress(p) for p in progresses]}


@router.get('/tlresetpassword', auth=jwt_auth, response=PageInfoOut)
def tlresetpassword(request):
    return {'page': 'tlresetpassword'}


@router.get('/adminresetpassword', auth=jwt_auth, response=PageInfoOut)
def admineresetpassword(request):
    return {'page': 'adminresetpassword'}


@router.get('/admintlprogresses', auth=jwt_auth, response=AdminProgressFilterOut)
def admintlprogresses(
    request,
    teamlead: Optional[str] = None,
    project: Optional[str] = None,
    module: Optional[str] = None,
    status: Optional[str] = None,
    submitted: Optional[str] = None,
    submit_date: Optional[str] = None,
):
    teamleads = TeamLead.objects.all()
    tl_ids = teamleads.values_list('user_id', flat=True)
    users = CustomUser.objects.filter(id__in=tl_ids)
    progresses = Progress.objects.filter(user__in=users)

    projects = Project.objects.all()
    modules = Module.objects.all()
    statuses = [choice[0] for choice in Progress.STATUS_CHOICES]

    selected_tl = teamlead
    selected_project = project
    selected_module = module
    selected_status = status
    selected_submitted = submitted
    selected_submit_date = submit_date

    if selected_tl:
        progresses = progresses.filter(user_id=selected_tl)
    if selected_project:
        progresses = progresses.filter(project_id=selected_project)
    if selected_module:
        progresses = progresses.filter(module_id=selected_module)
    if selected_status:
        progresses = progresses.filter(status=selected_status)
    if selected_submitted:
        if selected_submitted == 'yes':
            progresses = progresses.exclude(submit_progress='')
        elif selected_submitted == 'no':
            progresses = progresses.filter(submit_progress='')
    if selected_submit_date:
        progresses = progresses.filter(submit_date=selected_submit_date)

    selected = {
        'teamlead': selected_tl or '',
        'project': selected_project or '',
        'module': selected_module or '',
        'status': selected_status or '',
        'submitted': selected_submitted or '',
        'submit_date': selected_submit_date or '',
    }

    return {
        'teamleads': [_serialize_tl_item(tl) for tl in teamleads],
        'projects': [_serialize_project(p) for p in projects],
        'modules': [_serialize_module(m) for m in modules],
        'statuses': statuses,
        'progresses': [_serialize_progress(p) for p in progresses],
        'selected': selected,
    }


@router.get('/admindevprogresses', auth=jwt_auth, response=AdminProgressFilterOut)
def admindevprogresses(
    request,
    teamlead: Optional[str] = None,
    project: Optional[str] = None,
    module: Optional[str] = None,
    status: Optional[str] = None,
    submitted: Optional[str] = None,
    submit_date: Optional[str] = None,
):
    user_ids = Developer.objects.values_list('user_id', flat=True)
    progresses = Progress.objects.filter(user__id__in=user_ids)

    teamlead_id = teamlead
    project_id = project
    module_id = module

    if teamlead_id:
        progresses = progresses.filter(module__project__teamlead__user__id=teamlead_id)
    if project_id:
        progresses = progresses.filter(module__project__id=project_id)
    if module_id:
        progresses = progresses.filter(module__id=module_id)
    if status:
        progresses = progresses.filter(status=status)
    if submitted == 'yes':
        progresses = progresses.exclude(submit_progress='')
    elif submitted == 'no':
        progresses = progresses.filter(submit_progress='')
    if submit_date:
        progresses = progresses.filter(submit_date=submit_date)

    teamleads = TeamLead.objects.all()
    projects = Project.objects.all()
    modules = Module.objects.all()
    statuses = list(Progress.objects.values_list('status', flat=True).distinct())

    return {
        'progresses': [_serialize_progress(p) for p in progresses],
        'teamleads': [_serialize_tl_item(tl) for tl in teamleads],
        'projects': [_serialize_project(p) for p in projects],
        'modules': [_serialize_module(m) for m in modules],
        'statuses': statuses,
        'selected': {
            'teamlead': teamlead_id,
            'project': project_id,
            'module': module_id,
            'status': status,
            'submitted': submitted,
            'submit_date': submit_date,
        },
    }