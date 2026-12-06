import os
import sys

# 将项目根目录加入 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, get_db
from main import app
from fastapi.testclient import TestClient
from init_db import init_data

# 使用内存数据库进行测试
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """在整个测试会话开始前创建表结构并初始化基础数据"""
    Base.metadata.create_all(bind=engine)
    # 复用 init_db 的逻辑，但使用测试引擎
    from auth import get_password_hash
    from models import Department, Role, Menu, User, UserRole, RoleMenu
    db = TestingSessionLocal()
    try:
        # Departments
        if db.query(Department).count() == 0:
            db.add_all([
                Department(id=1, parent_id=0, dept_name="门诊部", dept_code="OUTPATIENT"),
                Department(id=2, parent_id=0, dept_name="住院部", dept_code="INPATIENT"),
                Department(id=3, parent_id=0, dept_name="药房", dept_code="PHARMACY"),
                Department(id=4, parent_id=0, dept_name="医技科室", dept_code="MEDICAL_TECH"),
                Department(id=8, parent_id=0, dept_name="测试中心", dept_code="TEST_CENTER"),
            ])
            db.commit()
        # Roles
        if db.query(Role).count() == 0:
            db.add_all([
                Role(id=1, role_code="SYS_ADMIN", role_name="系统管理员", data_scope=1),
                Role(id=2, role_code="MEDICAL_TESTER", role_name="医疗业务测试工程师", data_scope=1),
                Role(id=3, role_code="DEPT_COLLABORATOR", role_name="科室协作测试人员", data_scope=2),
                Role(id=4, role_code="TEST_LEAD", role_name="测试Lead", data_scope=1),
            ])
            db.commit()
        # Menus (simplified set covering all test permissions)
        if db.query(Menu).count() == 0:
            menus = [
                Menu(id=11, parent_id=10, menu_name="业务流程库", menu_code="process", permission="process:read", menu_type=2, path="/process", sort_order=1),
                Menu(id=12, parent_id=11, menu_name="流程新增", menu_code="process:create", permission="process:create", menu_type=3, sort_order=1),
                Menu(id=13, parent_id=11, menu_name="流程编辑", menu_code="process:update", permission="process:update", menu_type=3, sort_order=2),
                Menu(id=14, parent_id=11, menu_name="流程删除", menu_code="process:delete", permission="process:delete", menu_type=3, sort_order=3),
                Menu(id=15, parent_id=10, menu_name="测试用例", menu_code="test-case", permission="test-case:read", menu_type=2, path="/test-case", sort_order=2),
                Menu(id=16, parent_id=15, menu_name="用例新增", menu_code="test-case:create", permission="test-case:create", menu_type=3, sort_order=1),
                Menu(id=17, parent_id=15, menu_name="用例编辑", menu_code="test-case:update", permission="test-case:update", menu_type=3, sort_order=2),
                Menu(id=18, parent_id=15, menu_name="用例删除", menu_code="test-case:delete", permission="test-case:delete", menu_type=3, sort_order=3),
                Menu(id=19, parent_id=10, menu_name="测试数据", menu_code="test-data", permission="test-data:read", menu_type=2, path="/test-data", sort_order=3),
                Menu(id=20, parent_id=10, menu_name="测试任务", menu_code="test-task", permission="test-task:read", menu_type=2, path="/test-task", sort_order=4),
                Menu(id=21, parent_id=10, menu_name="测试执行", menu_code="execution", permission="execution:read", menu_type=2, path="/execution", sort_order=5),
                Menu(id=31, parent_id=30, menu_name="贯通场景", menu_code="e2e-scenario", permission="e2e:read", menu_type=2, path="/e2e", sort_order=1),
                Menu(id=41, parent_id=40, menu_name="测试报告", menu_code="test-report", permission="report:read", menu_type=2, path="/report", sort_order=1),
                Menu(id=42, parent_id=40, menu_name="统计看板", menu_code="statistics", permission="statistics:read", menu_type=2, path="/dashboard", sort_order=2),
                Menu(id=43, parent_id=40, menu_name="费用核对", menu_code="fee-check", permission="statistics:read", menu_type=2, path="/fee-check", sort_order=3),
            ]
            db.add_all(menus)
            db.commit()

        # Role-Menu mapping (admin gets all test menus)
        if db.query(RoleMenu).count() == 0:
            menu_ids = [11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 31, 41, 42, 43]
            for mid in menu_ids:
                db.add(RoleMenu(role_id=1, menu_id=mid))
            db.commit()

        # Admin user
        if db.query(User).count() == 0:
            db.add(User(id=1, username="admin", password_hash=get_password_hash("Admin@123"), real_name="系统管理员", dept_id=8, status=1))
            db.commit()
            db.add(UserRole(user_id=1, role_id=1))
            db.commit()
    finally:
        db.close()
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session():
    """每个测试用例使用独立的数据库会话"""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def client(db_session):
    """返回配置好依赖覆盖的 TestClient"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture
def admin_token(client):
    """登录管理员并返回 accessToken"""
    resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "Admin@123"})
    assert resp.status_code == 200
    return resp.json()["data"]["accessToken"]

@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}
