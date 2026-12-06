from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import User, UserRole, Department
from schemas.auth import UserOut, UserCreate
from schemas.common import Result, PageResult, PageParams
from dependencies import get_current_user, require_permissions, apply_dept_filter
from auth import get_password_hash
from typing import List

router = APIRouter(prefix="/api/v1/users", tags=["用户管理"])

@router.get("", response_model=Result[PageResult[UserOut]])
def list_users(params: PageParams = Depends(), keyword: str = None, db: Session = Depends(get_db), user: User = Depends(require_permissions("user:read"))):
    query = db.query(User).filter(User.deleted == False)
    query = apply_dept_filter(query, User, user, db)
    if keyword:
        query = query.filter((User.username.contains(keyword)) | (User.real_name.contains(keyword)))
    total = query.count()
    items = query.offset((params.pageNum - 1) * params.pageSize).limit(params.pageSize).all()
    out = []
    for u in items:
        dept = db.query(Department).filter(Department.id == u.dept_id).first()
        out.append(UserOut(id=u.id, username=u.username, realName=u.real_name, phone=u.phone, email=u.email,
                           avatar=u.avatar, deptId=u.dept_id, deptName=dept.dept_name if dept else None,
                           status=u.status, createTime=str(u.create_time)))
    return Result(data=PageResult(total=total, pages=(total + params.pageSize - 1) // params.pageSize,
                                   pageNum=params.pageNum, pageSize=params.pageSize, list=out))

@router.get("/{id}", response_model=Result[UserOut])
def get_user(id: int, db: Session = Depends(get_db), user: User = Depends(require_permissions("user:read"))):
    u = db.query(User).filter(User.id == id, User.deleted == False).first()
    if not u:
        raise HTTPException(status_code=404, detail="用户不存在")
    dept = db.query(Department).filter(Department.id == u.dept_id).first()
    return Result(data=UserOut(id=u.id, username=u.username, realName=u.real_name, phone=u.phone, email=u.email,
                               avatar=u.avatar, deptId=u.dept_id, deptName=dept.dept_name if dept else None,
                               status=u.status, createTime=str(u.create_time)))

@router.post("", response_model=Result[int])
def create_user(req: UserCreate, db: Session = Depends(get_db), user: User = Depends(require_permissions("user:create"))):
    if db.query(User).filter(User.username == req.username).first():
        raise HTTPException(status_code=409, detail="用户名已存在")
    u = User(username=req.username, password_hash=get_password_hash(req.password), real_name=req.real_name,
             phone=req.phone, email=req.email, dept_id=req.deptId, status=req.status)
    db.add(u)
    db.commit()
    db.refresh(u)
    for rid in req.roleIds:
        db.add(UserRole(user_id=u.id, role_id=rid))
    db.commit()
    return Result(data=u.id)

@router.put("/{id}", response_model=Result[bool])
def update_user(id: int, req: UserCreate, db: Session = Depends(get_db), user: User = Depends(require_permissions("user:update"))):
    u = db.query(User).filter(User.id == id, User.deleted == False).first()
    if not u:
        raise HTTPException(status_code=404, detail="用户不存在")
    u.real_name = req.real_name
    u.phone = req.phone
    u.email = req.email
    u.dept_id = req.deptId
    u.status = req.status
    if req.password:
        u.password_hash = get_password_hash(req.password)
    db.commit()
    db.query(UserRole).filter(UserRole.user_id == id).delete()
    for rid in req.roleIds:
        db.add(UserRole(user_id=id, role_id=rid))
    db.commit()
    return Result(data=True)

@router.delete("/{id}", response_model=Result[bool])
def delete_user(id: int, db: Session = Depends(get_db), user: User = Depends(require_permissions("user:delete"))):
    u = db.query(User).filter(User.id == id, User.deleted == False).first()
    if not u:
        raise HTTPException(status_code=404, detail="用户不存在")
    u.deleted = True
    db.commit()
    return Result(data=True)

@router.post("/{user_id}/roles/{role_id}", response_model=Result[bool])
def assign_role(user_id: int, role_id: int, db: Session = Depends(get_db), user: User = Depends(require_permissions("user:update"))):
    exists = db.query(UserRole).filter(UserRole.user_id == user_id, UserRole.role_id == role_id).first()
    if exists:
        return Result(data=True)
    db.add(UserRole(user_id=user_id, role_id=role_id))
    db.commit()
    return Result(data=True)

from fastapi import HTTPException
