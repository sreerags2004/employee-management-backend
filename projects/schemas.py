from datetime import date
from typing import Optional, List
from ninja import Schema


class MessageOut(Schema):
    status: str
    message: str
    redirect_to: Optional[str] = None


class TeamLeadSummaryOut(Schema):
    id: int
    user_id: int
    first_name: str
    last_name: str
    username: str
    email: str
    department_name: Optional[str] = None


class ViewDevAssignmentsOut(Schema):
    teamleads: List[TeamLeadSummaryOut]


class ProjectDetailOut(Schema):
    id: int
    project_name: str
    description: str
    requirement: Optional[str] = None
    client_name: Optional[str] = None
    client_detail: Optional[str] = None
    teamlead_id: Optional[int] = None
    teamlead_name: Optional[str] = None
    startdate: date
    enddate: date
    status: str


class EditProjectGetOut(Schema):
    project: ProjectDetailOut
    teamleads: List[TeamLeadSummaryOut]


class ModuleDetailOut(Schema):
    id: int
    module_name: str
    developer_id: Optional[int] = None
    developer_name: Optional[str] = None
    description: str
    requirement: Optional[str] = None
    project_id: int
    project_name: str
    startdate: date
    enddate: date
    status: str


class DevProgressGetOut(Schema):
    modules: List[ModuleDetailOut]


class ProgressDetailOut(Schema):
    id: int
    project_id: Optional[int] = None
    project_name: Optional[str] = None
    module_id: Optional[int] = None
    module_name: Optional[str] = None
    submit_date: date
    submit_progress: Optional[str] = None
    user_id: int
    username: str
    submit_description: str
    status: str


class DevEditProgressGetOut(Schema):
    modules: List[ModuleDetailOut]
    progress: ProgressDetailOut


class TlProjectUpdateGetOut(Schema):
    projects: List[ProjectDetailOut]


class ChangeProjectStatusIn(Schema):
    project: int
    status: str


class ChangeModuleStatusIn(Schema):
    module: int
    status: str


class ProjectListOut(Schema):
    projects: List[ProjectDetailOut]


class AssignedDevDetailOut(Schema):
    id: int
    username: str
    email: str
    department: str
    modules: List[str]
    projects: List[str]


class TlAssignedDevsOut(Schema):
    developers: List[AssignedDevDetailOut]


class DeveloperSummaryOut(Schema):
    id: int
    user_id: int
    first_name: str
    last_name: str
    username: str


class EditModuleGetOut(Schema):
    module: ModuleDetailOut
    projects: List[ProjectDetailOut]
    developers: List[DeveloperSummaryOut]


class UserBasicOut(Schema):
    id: int
    username: str
    first_name: str
    last_name: str
    email: str


class AdminDevViewProgressOut(Schema):
    progresses: List[ProgressDetailOut]
    user: UserBasicOut


class AssignProjectToTlGetOut(Schema):
    teamleads: List[TeamLeadSummaryOut]
    projecks: List[ProjectDetailOut]


class AssignProjectToTlIn(Schema):
    project: int
    teamlead: int
    startdate: str
    enddate: str


class AssignModuleToDevGetOut(Schema):
    developers: List[DeveloperSummaryOut]
    modules: List[ModuleDetailOut]
    projects: List[ProjectDetailOut]


class AssignModuleToDevIn(Schema):
    module: int
    developer: int
    startdate: str
    enddate: str


class ToggleProjectModuleItem(Schema):
    id: int
    module_name: str


class ToggleProjectOut(Schema):
    modules: List[ToggleProjectModuleItem]