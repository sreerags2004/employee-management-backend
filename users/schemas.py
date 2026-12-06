from typing import Optional, List
from ninja import Schema


class MessageSchema(Schema):
    status: str
    message: str
    redirect_to: Optional[str] = None


class LoginIn(Schema):
    username: str
    password: str


class TokenResponse(Schema):
    status: str
    access: str
    refresh: str
    user_id: int
    username: str
    user_type: int
    is_superuser: bool
    redirect_to: str


class RefreshTokenIn(Schema):
    refresh: str


class RefreshTokenOut(Schema):
    access: str


class ApproveCountOut(Schema):
    approve_count: int


class DepartmentOut(Schema):
    id: int
    dpt_name: str


class UserDetailOut(Schema):
    id: int
    first_name: str
    last_name: str
    username: str
    email: str
    user_type: int
    status: int
    department_id: Optional[int] = None
    department_name: Optional[str] = None
    address: Optional[str] = None
    phone_number: Optional[str] = None


class UserEditGetOut(Schema):
    user: UserDetailOut
    departments: List[DepartmentOut]


class UserEditIn(Schema):
    first_name: str
    last_name: str
    username: str
    email: str
    department: Optional[int] = None
    address: Optional[str] = None
    phonenumber: Optional[str] = None


class ProfileEditIn(Schema):
    first_name: str
    last_name: str
    username: str
    email: str
    address: Optional[str] = None
    phonenumber: Optional[str] = None


class ResetPasswordIn(Schema):
    opwd: str
    pwd: str


class StatusOut(Schema):
    status: str