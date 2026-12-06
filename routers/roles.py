from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Role, RoleMenu
from schemas.auth import RoleOut
from schemas.common import Result, PageResult, PageParams
from dependencies import get_current_user, require_permissions
from typing import List

router = APIRouter(prefix="/api/v1/roles", tags=["角色管理"])

@router.get("", response_model=Result[List[RoleOut]])
def list_roles(db: Session = Depends(get_db), user = Depends(require_permissions("role:read"))):
    items = db.query(Role).filter(Role.deleted == False, Role.status == 1).all()
    return Result(data=[RoleOut(id=r.id, roleCode=r.role_code, roleName=r.role_name, description=r.description, dataScope=r.data_scope, status=r.status) for r in items])

@router.post("", response_model=Result[int])
def create_role(req: RoleOut, db: Session = Depends(get_db), user = Depends(require_permissions("role:create"))):
    r = Role(role_code=req.roleCode, role_name=req.roleName, description=req.description, data_scope=req.dataScope, status=1)
    db.add(r)
    db.commit()
    db.refresh(r)
    return Result(data=r.id)

@router.put("/{id}", response_model=Result[bool])
def update_role(id: int, req: RoleOut, db: Session = Depends(get_db), user = Depends(require_permissions("role:update"))):
    r = db.query(Role).filter(Role.id == id, Role.deleted == False).first()
    if not r:
        raise HTTPException(status_code=404, detail="角色不存在")
    r.role_name = req.roleName
    r.description = req.description
    r.data_scope = req.dataScope
    db.commit()
    return Result(data=True)

@router.post("/{role_id}/menus", response_model=Result[bool])
def assign_menus(role_id: int, menu_ids: List[int], db: Session = Depends(get_db), user = Depends(require_permissions("role:update"))):
    db.query(RoleMenu).filter(RoleMenu.role_id == role_id).delete()
    for mid in menu_ids:
        db.add(RoleMenu(role_id=role_id, menu_id=mid))
    db.commit()
    return Result(data=True)

from fastapi import HTTPException
