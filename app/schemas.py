from datetime import date, datetime
from typing import Optional, List
from ninja import Schema


class DepartmentItem(Schema):
    id: int
    dpt_name: str


class PageInfoOut(Schema):
    page: str
    departments: Optional[List[DepartmentItem]] = None


class UserSummaryOut(Schema):
    id: int
    username: str
    first_name: str
    last_name: str
    email: str
    user_type: int
    status: int
    department_id: Optional[int] = None
    department_name: Optional[str] = None


class ApprovalListOut(Schema):
    users: List[UserSummaryOut]


class DeveloperProfileOut(Schema):
    id: int
    user_id: int
    phone_number: Optional[str] = None
    course_completed: Optional[str] = None
    certification: Optional[str] = None
    address: str


class TeamLeadProfileOut(Schema):
    id: int
    user_id: int
    phone_number: Optional[str] = None
    address: str


class EditDevProfileOut(Schema):
    developer: DeveloperProfileOut
    user: UserSummaryOut


class TlProfileOut(Schema):
    teamlead: TeamLeadProfileOut
    user: UserSummaryOut


class EmployeeItemOut(Schema):
    id: int
    name: str
    role: str
    department: str
    phonenumber: Optional[str] = None
    email: str


class ViewEmployeesOut(Schema):
    users: List[EmployeeItemOut]


class TeamLeadSelectItem(Schema):
    id: int
    user_id: int
    first_name: str
    last_name: str
    username: str
    department_name: Optional[str] = None


class AdminProjectPageOut(Schema):
    teamleads: List[TeamLeadSelectItem]


class ProjectItemOut(Schema):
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


class ViewProjectsOut(Schema):
    projects: List[ProjectItemOut]


class DevAssignPageOut(Schema):
    teamleads: List[TeamLeadSelectItem]
    departments: List[DepartmentItem]


class ToggleDptIn(Schema):
    department_id: int


class ToggleDptUserItem(Schema):
    id: int
    first_name: str
    last_name: str


class ToggleDptOut(Schema):
    teamleads: List[ToggleDptUserItem]
    developers: List[ToggleDptUserItem]


class NotificationItemOut(Schema):
    id: int
    user_id: int
    message: str
    created_at: datetime
    is_read: bool


class NotificationListOut(Schema):
    notifications: List[NotificationItemOut]


class CountOut(Schema):
    count: int


class DeveloperSelectItem(Schema):
    id: int
    user_id: int
    first_name: str
    last_name: str
    username: str


class ModuleAssignPageOut(Schema):
    projects: List[ProjectItemOut]
    developers: List[DeveloperSelectItem]


class MessageOut(Schema):
    status: str
    message: str


class ModuleItemOut(Schema):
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


class ModuleListOut(Schema):
    modules: List[ModuleItemOut]


class ProgressItemOut(Schema):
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


class ProgressListOut(Schema):
    progresses: List[ProgressItemOut]


class ProgressFilterSelectedOut(Schema):
    teamlead: Optional[str] = None
    project: Optional[str] = None
    module: Optional[str] = None
    status: Optional[str] = None
    submitted: Optional[str] = None
    submit_date: Optional[str] = None


class AdminProgressFilterOut(Schema):
    teamleads: List[TeamLeadSelectItem]
    projects: List[ProjectItemOut]
    modules: List[ModuleItemOut]
    statuses: List[str]
    progresses: List[ProgressItemOut]
    selected: ProgressFilterSelectedOut