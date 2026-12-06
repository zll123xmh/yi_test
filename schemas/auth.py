from pydantic import BaseModel, Field
from typing import List, Optional

class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)

class LoginResponse(BaseModel):
    accessToken: str
    refreshToken: str
    expiresIn: int
    tokenType: str

class UserInfo(BaseModel):
    id: int
    username: str
    realName: str
    deptId: int
    avatar: Optional[str] = None

class MenuVO(BaseModel):
    menuId: int
    parentId: int
    menuName: str
    menuCode: str
    permission: Optional[str] = None
    menuType: int
    icon: Optional[str] = None
    path: Optional[str] = None
    component: Optional[str] = None
    sortOrder: int
    children: List["MenuVO"] = []

class CurrentUserInfo(BaseModel):
    userId: int
    username: str
    realName: str
    deptId: int
    deptName: Optional[str] = None
    avatar: Optional[str] = None
    roles: List[str]
    permissions: List[str]
    menus: List[MenuVO]
    dataScope: int

class RoleOut(BaseModel):
    id: int
    roleCode: str
    roleName: str
    description: Optional[str] = None
    dataScope: int
    status: int

class UserOut(BaseModel):
    id: int
    username: str
    realName: str
    phone: Optional[str] = None
    email: Optional[str] = None
    avatar: Optional[str] = None
    deptId: int
    deptName: Optional[str] = None
    status: int
    createTime: Optional[str] = None

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=6)
    realName: str = Field(..., min_length=1)
    phone: Optional[str] = None
    email: Optional[str] = None
    deptId: int
    status: int = 1
    roleIds: List[int] = []
