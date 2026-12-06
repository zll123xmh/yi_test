from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from auth import verify_password, create_access_token, create_refresh_token
from models import User, UserRole, Role, Menu, RoleMenu
from schemas.auth import LoginRequest, LoginResponse, CurrentUserInfo, MenuVO
from schemas.common import Result
from dependencies import get_current_user
import json

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])

def _build_menu_tree(menus):
    menu_map = {}
    roots = []
    for m in menus:
        vo = MenuVO(
            menuId=m.id, parentId=m.parent_id, menuName=m.menu_name,
            menuCode=m.menu_code, permission=m.permission, menuType=m.menu_type,
            icon=m.icon, path=m.path, component=m.component, sortOrder=m.sort_order,
            children=[]
        )
        menu_map[m.id] = vo
    for vo in menu_map.values():
        if vo.parentId == 0:
            roots.append(vo)
        else:
            parent = menu_map.get(vo.parentId)
            if parent:
                parent.children.append(vo)
    roots.sort(key=lambda x: x.sortOrder)
    return roots

@router.post("/login", response_model=Result[LoginResponse])
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == req.username, User.deleted == False).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    access = create_access_token({"sub": str(user.id), "username": user.username, "dept_id": user.dept_id})
    refresh = create_refresh_token({"sub": str(user.id)})
    return Result(data=LoginResponse(accessToken=access, refreshToken=refresh, expiresIn=1800, tokenType="Bearer"))

@router.post("/refresh", response_model=Result[dict])
def refresh_token(body: dict, db: Session = Depends(get_db)):
    from auth import decode_token
    payload = decode_token(body.get("refreshToken", ""))
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的刷新令牌")
    user = db.query(User).filter(User.id == int(payload["sub"]), User.deleted == False).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")
    access = create_access_token({"sub": str(user.id), "username": user.username, "dept_id": user.dept_id})
    refresh = create_refresh_token({"sub": str(user.id)})
    return Result(data={"accessToken": access, "refreshToken": refresh, "expiresIn": 1800, "tokenType": "Bearer"})

@router.get("/info", response_model=Result[CurrentUserInfo])
def get_info(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    role_ids = [ur.role_id for ur in db.query(UserRole).filter(UserRole.user_id == user.id).all()]
    roles = db.query(Role).filter(Role.id.in_(role_ids)).all() if role_ids else []
    role_codes = [r.role_code for r in roles]
    data_scope = roles[0].data_scope if roles else 2

    menu_ids = [rm.menu_id for rm in db.query(RoleMenu).filter(RoleMenu.role_id.in_(role_ids)).all()] if role_ids else []
    menus = db.query(Menu).filter(Menu.id.in_(menu_ids), Menu.status == 1).order_by(Menu.sort_order).all() if menu_ids else []
    perms = list({m.permission for m in menus if m.permission})

    return Result(data=CurrentUserInfo(
        userId=user.id, username=user.username, realName=user.real_name,
        deptId=user.dept_id, deptName=user.dept.dept_name if user.dept else None,
        avatar=user.avatar, roles=role_codes, permissions=perms,
        menus=_build_menu_tree(menus), dataScope=data_scope
    ))

@router.post("/logout", response_model=Result[None])
def logout():
    return Result()
