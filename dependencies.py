from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db
from models import User, Role, Menu, UserRole, RoleMenu, Department
from auth import decode_token
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)
security = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未提供认证令牌")
    payload = decode_token(credentials.credentials)
    if not payload or payload.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的认证令牌")
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无法验证用户身份")
    user = db.query(User).filter(User.id == int(user_id), User.deleted == False).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在或已被禁用")
    return user

def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[User]:
    if not credentials:
        return None
    payload = decode_token(credentials.credentials)
    if not payload or payload.get("type") != "access":
        return None
    user_id = payload.get("sub")
    if not user_id:
        return None
    return db.query(User).filter(User.id == int(user_id), User.deleted == False).first()

def get_user_permissions(user: User, db: Session) -> List[str]:
    role_ids = [ur.role_id for ur in db.query(UserRole).filter(UserRole.user_id == user.id).all()]
    if not role_ids:
        return []
    menu_ids = [rm.menu_id for rm in db.query(RoleMenu).filter(RoleMenu.role_id.in_(role_ids)).all()]
    if not menu_ids:
        return []
    perms = db.query(Menu.permission).filter(Menu.id.in_(menu_ids), Menu.permission.isnot(None)).distinct().all()
    return [p[0] for p in perms]

def require_permissions(*required_perms: str):
    def checker(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
        user_perms = get_user_permissions(user, db)
        missing = [p for p in required_perms if p not in user_perms]
        if missing:
            logger.warning(f"User {user.id} missing permissions: {missing}")
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="权限不足")
        return user
    return checker

def get_dept_scope(user: User, db: Session) -> Optional[List[int]]:
    role_ids = [ur.role_id for ur in db.query(UserRole).filter(UserRole.user_id == user.id).all()]
    if not role_ids:
        return [user.dept_id]
    roles = db.query(Role).filter(Role.id.in_(role_ids)).all()
    # Use the most permissive data_scope among roles
    data_scopes = [r.data_scope for r in roles]
    if 1 in data_scopes:  # ALL
        return None
    if 3 in data_scopes:  # DEPT_AND_CHILDREN
        dept_ids = _get_child_dept_ids(db, user.dept_id)
        return dept_ids
    return [user.dept_id]

def _get_child_dept_ids(db: Session, dept_id: int) -> List[int]:
    result = [dept_id]
    to_process = [dept_id]
    while to_process:
        current = to_process.pop(0)
        children = db.query(Department).filter(Department.parent_id == current).all()
        for child in children:
            if child.id not in result:
                result.append(child.id)
                to_process.append(child.id)
    return result

def apply_dept_filter(query, model, user: User, db: Session):
    scope = get_dept_scope(user, db)
    if scope is not None and hasattr(model, "dept_id"):
        query = query.filter(model.dept_id.in_(scope))
    return query
