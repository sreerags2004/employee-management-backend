from datetime import datetime
from typing import Optional
from django.shortcuts import get_object_or_404
from django.utils import timezone
from ninja import Router, Form, File
from ninja.files import UploadedFile
from employeemanagement.auth import jwt_auth
from users.models import CustomUser, Department, TeamLead, Developer
from projects.models import Project, Notification, TeamleadDevRel, Module, Progress
from projects.schemas import (
    MessageOut,
    ViewDevAssignmentsOut,
    EditProjectGetOut,
    DevProgressGetOut,
    DevEditProgressGetOut,
    TlProjectUpdateGetOut,
    ChangeProjectStatusIn,
    ChangeModuleStatusIn,
    ProjectListOut,
    TlAssignedDevsOut,
    EditModuleGetOut,
    AdminDevViewProgressOut,
    AssignProjectToTlGetOut,
    AssignProjectToTlIn,
    AssignModuleToDevGetOut,
    AssignModuleToDevIn,
    ToggleProjectOut,
)

router = Router()


def _serialize_tl(tl: TeamLead) -> dict:
    return {
        'id': tl.id,
        'user_id': tl.user.id,
        'first_name': tl.user.first_name,
        'last_name': tl.user.last_name,
        'username': tl.user.username,
        'email': tl.user.email,
        'department_name': tl.user.department.dpt_name if tl.user.department else None,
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


@router.post('/assignproject', auth=jwt_auth, response={200: MessageOut, 400: MessageOut})
def assignproject(
    request,
    prj_name: str = Form(...),
    description: str = Form(...),
    client_name: Optional[str] = Form(None),
    client_detail: Optional[str] = Form(None),
    startdate: str = Form(...),
    enddate: str = Form(...),
    requirement: Optional[UploadedFile] = File(None),
):
    parsed_startdate = datetime.strptime(startdate, '%Y-%m-%d').date()
    parsed_enddate = datetime.strptime(enddate, '%Y-%m-%d').date()
    if Project.objects.filter(project_name=prj_name).exists():
        return 400, {'status': 'warning', 'message': 'Project Name Already exists', 'redirect_to': 'adminproject'}
    else:
        project = Project(
            project_name=prj_name,
            description=description,
            requirement=requirement,
            client_name=client_name,
            client_detail=client_detail,
            startdate=parsed_startdate,
            enddate=parsed_enddate,
        )
        project.save()
        return 200, {'status': 'success', 'message': f'Project:{prj_name} Created ', 'redirect_to': 'viewprojects'}


@router.post('/assign_dev_to_tl', auth=jwt_auth, response={200: MessageOut, 400: MessageOut})
def assign_dev_to_tl(
    request,
    teamlead: int = Form(...),
    developer: int = Form(...),
    department: int = Form(...),
):
    user_obj1 = CustomUser.objects.get(id=teamlead)
    tl = TeamLead.objects.get(user=user_obj1)
    user_obj2 = CustomUser.objects.get(id=developer)
    dev = Developer.objects.get(user=user_obj2)
    department_obj = Department.objects.get(id=department)
    if TeamleadDevRel.objects.filter(teamlead=tl, developer=dev).exists():
        return 400, {'status': 'error', 'message': 'Already assigned', 'redirect_to': 'devassignpage'}
    else:
        tldevrel = TeamleadDevRel(teamlead=tl, developer=dev, department=department_obj)
        tldevrel.save()
    message = f'you have been assigned under Team Lead {user_obj1.first_name} {user_obj1.last_name}'
    notification = Notification(user=user_obj2, message=message)
    notification.save()
    return 200, {
        'status': 'success',
        'message': f'{dev.user.first_name} assigned to {tl.user.first_name}',
        'redirect_to': 'viewdevassignments',
    }


@router.get('/viewdevassignments', auth=jwt_auth, response=ViewDevAssignmentsOut)
def viewdevassignments(request):
    teamleads = TeamLead.objects.all()
    return {'teamleads': [_serialize_tl(tl) for tl in teamleads]}


@router.post('/start_project/{k}', auth=jwt_auth, response=MessageOut)
def start_project(request, k: int):
    users = CustomUser.objects.filter(is_superuser=True)
    project = Project.objects.get(id=k)
    project.status = 'in_progress'
    project.save()
    tl = request.user
    time_now = timezone.now()
    formatted_time = time_now.strftime('%d %b %Y, %I:%M %p')
    message = f'{project.teamlead.user.first_name} has started {project.project_name} at {formatted_time}'
    message_tl = f'You started  project:{project.project_name} at: {formatted_time} '
    for user in users:
        notification = Notification(user=user, message=message, created_at=time_now)
        notificationtl = Notification(user=tl, message=message_tl, created_at=time_now)
        notification.save()
        notificationtl.save()
    return {'status': 'success', 'message': message_tl, 'redirect_to': 'moduleassignpage'}


@router.get('/editproject/{k}', auth=jwt_auth, response=EditProjectGetOut)
def get_editproject(request, k: int):
    project = Project.objects.get(id=k)
    teamleads = TeamLead.objects.all()
    return {
        'project': _serialize_project(project),
        'teamleads': [_serialize_tl(tl) for tl in teamleads],
    }


@router.post('/editproject/{k}', auth=jwt_auth, response={200: MessageOut, 400: MessageOut})
def post_editproject(
    request,
    k: int,
    prj_name: str = Form(...),
    description: str = Form(...),
    client_name: Optional[str] = Form(None),
    client_detail: Optional[str] = Form(None),
    startdate: str = Form(...),
    enddate: str = Form(...),
    teamlead: int = Form(...),
    requirement: Optional[UploadedFile] = File(None),
):
    project = Project.objects.get(id=k)
    project.description = description
    project.client_name = client_name
    project.client_detail = client_detail
    if requirement:
        project.requirement = requirement
    project.startdate = datetime.strptime(startdate, '%Y-%m-%d').date()
    project.enddate = datetime.strptime(enddate, '%Y-%m-%d').date()
    teamlead_obj = TeamLead.objects.get(id=teamlead)
    project.teamlead = teamlead_obj
    if Project.objects.filter(project_name=prj_name).exclude(id=k).exists():
        return 400, {'status': 'warning', 'message': 'Project Name Already exists', 'redirect_to': 'adminproject'}
    else:
        project.project_name = prj_name
        project.save()
        message = f'You"re Project {project.project_name} details has been edited'
        notification = Notification(user=teamlead_obj.user, message=message)
        notification.save()
        message2 = f'you edited project {project.project_name}'
        user = request.user
        notification2 = Notification(message=message2, user=user)
        notification2.save()
        return 200, {
            'status': 'success',
            'message': f'Project:{project.project_name} details Edited ',
            'redirect_to': 'viewprojects',
        }


@router.delete('/deleteproject/{k}', auth=jwt_auth, response=MessageOut)
def deleteproject(request, k: int):
    project = Project.objects.get(id=k)
    user = request.user
    project_name = project.project_name
    message1 = f'{project_name} has been deleted by admin'
    message2 = f'you deleted project {project_name}'
    notification2 = Notification(message=message2, user=user)
    notification2.save()
    project.delete()
    return {'status': 'warning', 'message': f'{project_name} has been deleted', 'redirect_to': 'viewprojects'}


@router.post('/assignmodule', auth=jwt_auth, response={200: MessageOut, 400: MessageOut})
def assignmodule(
    request,
    module_name: str = Form(...),
    description: str = Form(...),
    project: int = Form(...),
    startdate: str = Form(...),
    enddate: str = Form(...),
    requirement: Optional[UploadedFile] = File(None),
):
    project_obj = Project.objects.get(id=project)
    parsed_startdate = datetime.strptime(startdate, '%Y-%m-%d').date()
    parsed_enddate = datetime.strptime(enddate, '%Y-%m-%d').date()
    if parsed_startdate > parsed_enddate:
        return 400, {
            'status': 'error',
            'message': 'End date cannot be earlier than start date!',
            'redirect_to': 'moduleassignpage',
        }
    module = Module(
        module_name=module_name,
        description=description,
        requirement=requirement,
        project=project_obj,
        startdate=parsed_startdate,
        enddate=parsed_enddate,
    )
    module.save()
    message_tl = f'you created {module.module_name} module '
    user = request.user
    notification_tl = Notification(message=message_tl, user=user)
    notification_tl.save()
    return 200, {
        'status': 'success',
        'message': f'you created {module.module_name} module  ',
        'redirect_to': 'tldev',
    }


@router.post('/devmodulestatus/{k}', auth=jwt_auth, response=MessageOut)
def devmodulestatus(request, k: int):
    module = Module.objects.get(id=k)
    if module.status == 'not_started':
        module.status = 'in_progress'
        user_dev = Developer.objects.get(user=request.user)
        tl = TeamleadDevRel.objects.get(developer=user_dev)
        tl = tl.teamlead
        user_tl = tl.user
        message_dev = f'You Started working on module : {module.module_name}'
        message_tl = f'{module.developer.user.username} started working on module :{module.module_name}'
        notification_dev = Notification(message=message_dev, user=request.user)
        notification_tl = Notification(message=message_tl, user=user_tl)
        notification_dev.save()
        notification_tl.save()
        module.save()
        return {
            'status': 'success',
            'message': f'You Started working on module : {module.module_name}',
            'redirect_to': 'devmodule',
        }
    return {'status': 'info', 'message': f'Module status is {module.status}', 'redirect_to': 'devmodule'}


@router.get('/devprogress', auth=jwt_auth, response=DevProgressGetOut)
def get_devprogress(request):
    user = request.user
    developer = Developer.objects.get(user=user)
    modules = Module.objects.filter(developer=developer).exclude(status='completed')
    return {'modules': [_serialize_module(m) for m in modules]}


@router.post('/devprogress', auth=jwt_auth, response=MessageOut)
def post_devprogress(
    request,
    module: int = Form(...),
    description: str = Form(...),
    status: str = Form(...),
    submit_progress: Optional[UploadedFile] = File(None),
):
    user = request.user
    developer = Developer.objects.get(user=user)
    module_obj = Module.objects.get(id=module)
    submit_date = timezone.now()
    progress = Progress(
        user=user,
        module=module_obj,
        submit_progress=submit_progress,
        submit_date=submit_date,
        submit_description=description,
        status=status,
    )
    teamlead = TeamleadDevRel.objects.get(developer=developer)
    if status == 'in_progress':
        message_tl = f' {user.username} updated module **{module_obj.module_name}**: Status → On Progress.'
        message_dev = f' You marked module **{module_obj.module_name}** as On Progress.'
    elif status == 'delayed':
        message_tl = f' {user.username} reported module **{module_obj.module_name}** as Delayed.'
        message_dev = f' You marked module **{module_obj.module_name}** as Delayed.'
    elif status == 'blocked':
        message_tl = f' {user.username} reported being Blocked on module **{module_obj.module_name}**.'
        message_dev = f' You marked module **{module_obj.module_name}** as Blocked.'
    elif status == 'completed':
        message_tl = f'🎉 {user.username} completed module **{module_obj.module_name}**.'
        message_dev = f'🎉 You marked module **{module_obj.module_name}** as Completed.'
    else:
        message_tl = f'{user.username} submitted progress on module **{module_obj.module_name}**.'
        message_dev = f' You updated progress on module **{module_obj.module_name}**.'
    Notification.objects.create(user=teamlead.teamlead.user, message=message_tl)
    Notification.objects.create(user=user, message=message_dev)
    progress.save()
    return {'status': 'success', 'message': 'progress updated', 'redirect_to': 'viewdevprogress'}


@router.get('/deveditprogress/{k}', auth=jwt_auth, response=DevEditProgressGetOut)
def get_deveditprogress(request, k: int):
    user = request.user
    developer = Developer.objects.get(user=user)
    modules = Module.objects.filter(developer=developer).exclude(status='completed')
    progress = Progress.objects.get(id=k)
    return {
        'modules': [_serialize_module(m) for m in modules],
        'progress': _serialize_progress(progress),
    }


@router.post('/deveditprogress/{k}', auth=jwt_auth, response=MessageOut)
def post_deveditprogress(
    request,
    k: int,
    module: int = Form(...),
    description: str = Form(...),
    status: str = Form(...),
    submit_progress: Optional[UploadedFile] = File(None),
):
    user = request.user
    developer = Developer.objects.get(user=user)
    progress = Progress.objects.get(id=k)
    progress.module = Module.objects.get(id=module)
    if submit_progress:
        progress.submit_progress = submit_progress
    progress.submit_date = timezone.now()
    progress.submit_description = description
    progress.status = status
    teamlead = TeamleadDevRel.objects.get(developer=developer)
    if progress.status == 'in_progress':
        message_tl = f' {user.username} updated progress for module **{progress.module.module_name}** → Status: On Progress.'
        message_dev = f' You updated progress for module **{progress.module.module_name}** → Status: On Progress.'
    elif progress.status == 'delayed':
        message_tl = f' {user.username} updated progress for module **{progress.module.module_name}** → Status: Delayed.'
        message_dev = f' You updated progress for module **{progress.module.module_name}** → Status: Delayed.'
    elif progress.status == 'blocked':
        message_tl = f' {user.username} updated progress for module **{progress.module.module_name}** → Status: Blocked.'
        message_dev = f' You updated progress for module **{progress.module.module_name}** → Status: Blocked.'
    elif progress.status == 'completed':
        message_tl = f'🎉 {user.username} marked module **{progress.module.module_name}** as Completed (edited submission).'
        message_dev = f'🎉 You updated module **{progress.module.module_name}** and marked it as Completed.'
    else:
        message_tl = f' {user.username} updated progress details for module **{progress.module.module_name}**.'
        message_dev = f' You updated progress details for module **{progress.module.module_name}**.'
        message_tl = f'{user.username} submitted progress on module **{progress.module.module_name}**.'
        message_dev = f' You updated progress on module **{progress.module.module_name}**.'
    Notification.objects.create(user=teamlead.teamlead.user, message=message_tl)
    Notification.objects.create(user=user, message=message_dev)
    progress.save()
    return {'status': 'success', 'message': 'progress updated', 'redirect_to': 'viewdevprogress'}


@router.get('/tl_project_update_view', auth=jwt_auth, response=TlProjectUpdateGetOut)
def get_tl_project_update_view(request):
    user = request.user
    tl = TeamLead.objects.get(user=user)
    projects = Project.objects.filter(teamlead=tl).exclude(status='completed')
    return {'projects': [_serialize_project(p) for p in projects]}


@router.post('/tl_project_update_view', auth=jwt_auth, response=MessageOut)
def post_tl_project_update_view(
    request,
    submit_date: str = Form(...),
    submit_description: str = Form(...),
    project: int = Form(...),
    status: str = Form(...),
    submit_progress: Optional[UploadedFile] = File(None),
):
    user = request.user
    project_obj = Project.objects.get(id=project)
    if status == 'in_progress':
        message_adm = f' {user.username} updated project **{project_obj.project_name}**: Status → On Progress.'
        message_tl = f' You marked project **{project_obj.project_name}** as On Progress.'
    elif status == 'delayed':
        message_adm = f' {user.username} reported project **{project_obj.project_name}** as Delayed.'
        message_tl = f' You marked project **{project_obj.project_name}** as Delayed.'
    elif status == 'blocked':
        message_adm = f' {user.username} reported being Blocked on project **{project_obj.project_name}**.'
        message_tl = f' You marked project **{project_obj.project_name}** as Blocked.'
    elif status == 'completed':
        message_adm = f'🎉 {user.username} completed project **{project_obj.project_name}**.'
        message_tl = f'🎉 You marked project **{project_obj.project_name}** as Completed.'
    else:
        message_adm = f'{user.username} submitted progress on project **{project_obj.project_name}**.'
        message_tl = f' You updated progress on project **{project_obj.project_name}**.'
    adms = CustomUser.objects.filter(is_superuser=True)
    for adm in adms:
        Notification.objects.create(user=adm, message=message_adm).save()
    Notification.objects.create(user=user, message=message_tl).save()
    progress = Progress(
        user=user,
        project=project_obj,
        submit_date=submit_date,
        submit_description=submit_description,
        submit_progress=submit_progress,
        status=status,
    )
    progress.save()
    return {'status': 'success', 'message': 'progress updated', 'redirect_to': 'tlprogress'}


@router.get('/changeprojectstatus', auth=jwt_auth, response=ProjectListOut)
def get_changeprojectstatus(request):
    projects = Project.objects.all()
    return {'projects': [_serialize_project(p) for p in projects]}


@router.post('/changeprojectstatus', auth=jwt_auth, response=MessageOut)
def post_changeprojectstatus(request, payload: ChangeProjectStatusIn):
    user = request.user
    project = Project.objects.get(id=payload.project)
    new_status = payload.status
    project.status = new_status
    project.save()

    if new_status == 'in_progress':
        msg_admin = f'You marked project **{project.project_name}** as In Progress.'
        msg_tl = f'Admin updated project **{project.project_name}** → In Progress.'
        msg_dev = f'Project **{project.project_name}** is now In Progress by Admin.'
    elif new_status == 'delayed':
        msg_admin = f'You marked project **{project.project_name}** as Delayed.'
        msg_tl = f'Admin marked project **{project.project_name}** as Delayed.'
        msg_dev = f'Project **{project.project_name}** is marked as Delayed by Admin.'
    elif new_status == 'blocked':
        msg_admin = f'You marked project **{project.project_name}** as Blocked.'
        msg_tl = f'Admin marked project **{project.project_name}** as Blocked.'
        msg_dev = f'Project **{project.project_name}** is Blocked. Contact Admin.'
    elif new_status == 'completed':
        msg_admin = f'🎉 You completed project **{project.project_name}**.'
        msg_tl = f'Admin marked project **{project.project_name}** as Completed.'
        msg_dev = f'Project **{project.project_name}** has been Completed by Admin!'
        Module.objects.filter(project=project).update(status='completed')
    else:
        msg_admin = f'You updated project **{project.project_name}**.'
        msg_tl = f'Admin updated project **{project.project_name}**.'
        msg_dev = f'Project **{project.project_name}** was updated by Admin.'

    teamlead = project.teamlead
    Notification.objects.create(user=teamlead.user, message=msg_tl)

    dev_ids = TeamleadDevRel.objects.filter(teamlead=teamlead).values_list('developer_id', flat=True)
    devs = Developer.objects.filter(id__in=dev_ids)
    for dev in devs:
        Notification.objects.create(user=dev.user, message=msg_dev)

    Notification.objects.create(user=user, message=msg_admin)
    return {'status': 'success', 'message': 'Project status updated and notifications sent.'}


@router.get('/changemodulestatus', auth=jwt_auth, response=ProjectListOut)
def get_changemodulestatus(request):
    teamlead = TeamLead.objects.get(user=request.user)
    tl_devs_ids = TeamleadDevRel.objects.filter(teamlead=teamlead).values_list('developer_id', flat=True)
    projects = Project.objects.filter(teamlead=teamlead)
    return {'projects': [_serialize_project(p) for p in projects]}


@router.post('/changemodulestatus', auth=jwt_auth, response=MessageOut)
def post_changemodulestatus(request, payload: ChangeModuleStatusIn):
    user = request.user
    module = Module.objects.get(id=payload.module)
    new_status = payload.status
    module.status = new_status
    module.save()

    if new_status == 'in_progress':
        msg_admin = f'{user.username} marked module **{module.module_name}** as In Progress.'
        msg_tl = f'You marked module **{module.module_name}** as In Progress.'
        msg_dev = f'Team Lead updated module **{module.module_name}** → In Progress.'
    elif new_status == 'delayed':
        msg_admin = f'{user.username} reported module **{module.module_name}** as Delayed.'
        msg_tl = f'You marked module **{module.module_name}** as Delayed.'
        msg_dev = f'Module **{module.module_name}** is marked as Delayed by TL.'
    elif new_status == 'blocked':
        msg_admin = f'{user.username} reported module **{module.module_name}** as Blocked.'
        msg_tl = f'You marked module **{module.module_name}** as Blocked.'
        msg_dev = f'Module **{module.module_name}** is Blocked. Contact TL.'
    elif new_status == 'completed':
        msg_admin = f'🎉 {user.username} completed module **{module.module_name}**.'
        msg_tl = f'🎉 You marked module **{module.module_name}** as Completed.'
        msg_dev = f'Module **{module.module_name}** has been Completed!'
    else:
        msg_admin = f'{user.username} updated module **{module.module_name}**.'
        msg_tl = f'You updated module **{module.module_name}**.'
        msg_dev = f'Module **{module.module_name}** was updated by TL.'

    admin_users = CustomUser.objects.filter(is_superuser=True)
    for admin_user in admin_users:
        Notification.objects.create(user=admin_user, message=msg_admin)

    Notification.objects.create(user=user, message=msg_tl)
    Notification.objects.create(user=module.developer.user, message=msg_dev)
    return {'status': 'success', 'message': 'Module status updated and notifications sent.'}


@router.get('/tl_assigned_devs', auth=jwt_auth, response=TlAssignedDevsOut)
def tl_assigned_devs(request, tl_id: int):
    tl = TeamLead.objects.get(id=tl_id)
    devs = Developer.objects.filter(
        id__in=TeamleadDevRel.objects.filter(teamlead=tl).values_list('developer_id', flat=True)
    )
    dev_detail = []
    for dev in devs:
        modules = list(Module.objects.filter(developer=dev).values_list('module_name', flat=True))
        projectsm = list()
        for module_name in modules:
            module_obj = Module.objects.get(module_name=module_name)
            projectsm.append(module_obj.project.project_name)
        dev_detail.append({
            'id': dev.user.id,
            'username': dev.user.username,
            'email': dev.user.email,
            'department': dev.user.department.dpt_name,
            'modules': modules,
            'projects': projectsm,
        })
    return {'developers': dev_detail}


@router.get('/editmodule/{k}', auth=jwt_auth, response=EditModuleGetOut)
def get_editmodule(request, k: int):
    module = Module.objects.get(id=k)
    teamlead = TeamLead.objects.get(user=request.user)
    dev_ids = TeamleadDevRel.objects.filter(teamlead=teamlead).values_list('developer_id', flat=True)
    projects = Project.objects.filter(teamlead=teamlead)
    developers = Developer.objects.filter(id__in=dev_ids)
    return {
        'module': _serialize_module(module),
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


@router.post('/editmodule/{k}', auth=jwt_auth, response=MessageOut)
def post_editmodule(
    request,
    k: int,
    module_name: str = Form(...),
    description: str = Form(...),
    startdate: str = Form(...),
    enddate: str = Form(...),
    project: Optional[int] = Form(None),
    developer: Optional[int] = Form(None),
    requirement: Optional[UploadedFile] = File(None),
):
    module = Module.objects.get(id=k)
    parsed_startdate = datetime.strptime(startdate, '%Y-%m-%d').date()
    parsed_enddate = datetime.strptime(enddate, '%Y-%m-%d').date()
    module.module_name = module_name
    module.description = description
    if requirement:
        module.requirement = requirement
    if project:
        module.project = Project.objects.get(id=project)
    if developer:
        module.developer = Developer.objects.get(id=developer)
    module.startdate = parsed_startdate
    module.enddate = parsed_enddate
    module.save()

    user = request.user
    message_tl = f'You updated {module.module_name} module assigned to {module.developer.user.username} '
    notification_tl = Notification(message=message_tl, user=user)
    notification_tl.save()

    message_dev = f'Module {module.module_name} details were updated on '
    notification_dev = Notification(message=message_dev, user=module.developer.user)
    notification_dev.save()

    return {
        'status': 'success',
        'message': f'{module.module_name} module updated successfully!',
        'redirect_to': 'tldev',
    }


@router.delete('/deletemodule/{k}', auth=jwt_auth, response=MessageOut)
def deletemodule(request, k: int):
    module = Module.objects.get(id=k)
    user = request.user
    module_name = module.module_name
    dev_user = module.developer.user
    message_tl = f"You deleted the module '{module_name}' assigned to {dev_user.username}."
    Notification.objects.create(message=message_tl, user=user)

    message_dev = f"The module '{module_name}' assigned to you has been deleted by your Team Lead."
    Notification.objects.create(message=message_dev, user=dev_user)

    module.delete()
    return {
        'status': 'success',
        'message': f"Module '{module_name}' deleted successfully.",
        'redirect_to': 'tldev',
    }


@router.get('/admin_dev_view_progress/{k}', auth=jwt_auth, response=AdminDevViewProgressOut)
def admin_dev_view_progress(request, k: int):
    user = CustomUser.objects.get(id=k)
    progresses = Progress.objects.filter(user=user)
    return {
        'progresses': [_serialize_progress(p) for p in progresses],
        'user': {
            'id': user.id,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
        },
    }


@router.get('/assign_project_totl', auth=jwt_auth, response=AssignProjectToTlGetOut)
def get_assign_project_totl(request):
    tls = TeamLead.objects.all()
    projecks = Project.objects.all()
    return {
        'teamleads': [_serialize_tl(tl) for tl in tls],
        'projecks': [_serialize_project(p) for p in projecks],
    }


@router.post('/assign_project_totl', auth=jwt_auth, response=MessageOut)
def post_assign_project_totl(request, payload: AssignProjectToTlIn):
    project = Project.objects.get(id=payload.project)
    project.startdate = payload.startdate
    project.enddate = payload.enddate
    tl = TeamLead.objects.get(id=payload.teamlead)
    project.teamlead = tl
    project.save()
    Notification.objects.create(
        user=tl.user,
        message=f"You have been assigned to project '{project.project_name}'.",
    )
    Notification.objects.create(
        user=request.user,
        message=f"Project '{project.project_name}' has been assigned to Team Lead '{tl.user.username}'.",
    )
    return {
        'status': 'success',
        'message': f"Project '{project.project_name}' assigned to {tl.user.username} successfully!",
        'redirect_to': 'assign_project_totl',
    }


@router.get('/assign_module_todev', auth=jwt_auth, response=AssignModuleToDevGetOut)
def get_assign_module_todev(request):
    modules = Module.objects.all()
    teamlead = TeamLead.objects.get(user=request.user)
    dev_ids = TeamleadDevRel.objects.filter(teamlead=teamlead).values_list('developer_id', flat=True)
    devs = Developer.objects.filter(id__in=dev_ids)
    projects = Project.objects.filter(teamlead=teamlead)
    return {
        'developers': [
            {
                'id': d.id,
                'user_id': d.user.id,
                'first_name': d.user.first_name,
                'last_name': d.user.last_name,
                'username': d.user.username,
            }
            for d in devs
        ],
        'modules': [_serialize_module(m) for m in modules],
        'projects': [_serialize_project(p) for p in projects],
    }


@router.post('/assign_module_todev', auth=jwt_auth, response=MessageOut)
def post_assign_module_todev(request, payload: AssignModuleToDevIn):
    startdate = datetime.strptime(payload.startdate, '%Y-%m-%d').date()
    enddate = datetime.strptime(payload.enddate, '%Y-%m-%d').date()

    module = get_object_or_404(Module, id=payload.module)
    dev = get_object_or_404(Developer, id=payload.developer)

    module.developer = dev
    module.startdate = startdate
    module.enddate = enddate
    module.save()

    Notification.objects.create(
        user=dev.user,
        message=f"You have been assigned to module '{module.module_name}'.",
    )
    Notification.objects.create(
        user=request.user,
        message=f"Module '{module.module_name}' has been assigned to Developer '{dev.user.username}'.",
    )

    return {
        'status': 'success',
        'message': f"Module '{module.module_name}' assigned to {dev.user.username} successfully!",
        'redirect_to': 'assign_module_todev',
    }


@router.get('/toggleproject', auth=jwt_auth, response=ToggleProjectOut)
def toggleproject(request, project_id: int):
    project = Project.objects.get(id=project_id)
    modules = list(Module.objects.filter(project=project).values('id', 'module_name'))
    return {'modules': modules}