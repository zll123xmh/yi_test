from database import engine, Base, SessionLocal
from auth import get_password_hash
from models import (
    Department, Role, Menu, User, UserRole, RoleMenu,
    ProcessDef, ProcessNode, TestCase, TestData, TestPlan, TestTask, TestExecutionLog, TestReport
)

def init_data():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Departments
        if db.query(Department).count() == 0:
            depts = [
                Department(id=1, parent_id=0, dept_name="门诊部", dept_code="OUTPATIENT", sort_order=1),
                Department(id=2, parent_id=0, dept_name="住院部", dept_code="INPATIENT", sort_order=2),
                Department(id=3, parent_id=0, dept_name="药房", dept_code="PHARMACY", sort_order=3),
                Department(id=4, parent_id=0, dept_name="医技科室", dept_code="MEDICAL_TECH", sort_order=4),
                Department(id=5, parent_id=4, dept_name="检验科", dept_code="LABORATORY", sort_order=1),
                Department(id=6, parent_id=4, dept_name="放射科", dept_code="RADIOLOGY", sort_order=2),
                Department(id=7, parent_id=0, dept_name="收费处", dept_code="BILLING", sort_order=5),
                Department(id=8, parent_id=0, dept_name="测试中心", dept_code="TEST_CENTER", sort_order=6),
            ]
            db.add_all(depts)
            db.commit()

        # Roles
        if db.query(Role).count() == 0:
            roles = [
                Role(id=1, role_code="SYS_ADMIN", role_name="系统管理员", description="全部权限", data_scope=1),
                Role(id=2, role_code="MEDICAL_TESTER", role_name="医疗业务测试工程师", description="设计流程/用例/数据，执行测试", data_scope=1),
                Role(id=3, role_code="DEPT_COLLABORATOR", role_name="科室协作测试人员", description="参与本科室测试任务执行", data_scope=2),
                Role(id=4, role_code="TEST_LEAD", role_name="测试Lead", description="分配任务、审核报告、查看全局统计", data_scope=1),
                Role(id=5, role_code="OBSERVER", role_name="只读观察员", description="仅查看报告与统计", data_scope=1),
            ]
            db.add_all(roles)
            db.commit()

        # Menus
        if db.query(Menu).count() == 0:
            menus = [
                Menu(id=1, parent_id=0, menu_name="系统管理", menu_code="system", menu_type=1, sort_order=99),
                Menu(id=2, parent_id=1, menu_name="用户管理", menu_code="user", permission="user:read", menu_type=2, path="/system/user", component="system/user/index", sort_order=1),
                Menu(id=3, parent_id=2, menu_name="用户新增", menu_code="user:create", permission="user:create", menu_type=3, sort_order=1),
                Menu(id=4, parent_id=2, menu_name="用户编辑", menu_code="user:update", permission="user:update", menu_type=3, sort_order=2),
                Menu(id=5, parent_id=2, menu_name="用户删除", menu_code="user:delete", permission="user:delete", menu_type=3, sort_order=3),
                Menu(id=6, parent_id=1, menu_name="角色管理", menu_code="role", permission="role:read", menu_type=2, path="/system/role", component="system/role/index", sort_order=2),
                Menu(id=7, parent_id=6, menu_name="角色新增", menu_code="role:create", permission="role:create", menu_type=3, sort_order=1),
                Menu(id=8, parent_id=6, menu_name="角色编辑", menu_code="role:update", permission="role:update", menu_type=3, sort_order=2),

                Menu(id=10, parent_id=0, menu_name="测试管理", menu_code="test", menu_type=1, sort_order=1),
                Menu(id=11, parent_id=10, menu_name="业务流程库", menu_code="process", permission="process:read", menu_type=2, path="/process", component="test/process/index", sort_order=1),
                Menu(id=12, parent_id=11, menu_name="流程新增", menu_code="process:create", permission="process:create", menu_type=3, sort_order=1),
                Menu(id=13, parent_id=11, menu_name="流程编辑", menu_code="process:update", permission="process:update", menu_type=3, sort_order=2),
                Menu(id=14, parent_id=11, menu_name="流程删除", menu_code="process:delete", permission="process:delete", menu_type=3, sort_order=3),
                Menu(id=15, parent_id=10, menu_name="测试用例", menu_code="test-case", permission="test-case:read", menu_type=2, path="/test-case", component="test/case/index", sort_order=2),
                Menu(id=16, parent_id=15, menu_name="用例新增", menu_code="test-case:create", permission="test-case:create", menu_type=3, sort_order=1),
                Menu(id=17, parent_id=15, menu_name="用例编辑", menu_code="test-case:update", permission="test-case:update", menu_type=3, sort_order=2),
                Menu(id=18, parent_id=15, menu_name="用例删除", menu_code="test-case:delete", permission="test-case:delete", menu_type=3, sort_order=3),
                Menu(id=19, parent_id=10, menu_name="测试数据", menu_code="test-data", permission="test-data:read", menu_type=2, path="/test-data", component="test/data/index", sort_order=3),
                Menu(id=20, parent_id=10, menu_name="测试任务", menu_code="test-task", permission="test-task:read", menu_type=2, path="/test-task", component="test/task/index", sort_order=4),
                Menu(id=21, parent_id=10, menu_name="测试执行", menu_code="execution", permission="execution:read", menu_type=2, path="/execution", component="test/execution/index", sort_order=5),

                Menu(id=30, parent_id=0, menu_name="贯通测试", menu_code="e2e", menu_type=1, sort_order=2),
                Menu(id=31, parent_id=30, menu_name="贯通场景", menu_code="e2e-scenario", permission="e2e:read", menu_type=2, path="/e2e", component="e2e/scenario/index", sort_order=1),

                Menu(id=40, parent_id=0, menu_name="报告统计", menu_code="report", menu_type=1, sort_order=3),
                Menu(id=41, parent_id=40, menu_name="测试报告", menu_code="test-report", permission="report:read", menu_type=2, path="/report", component="report/list/index", sort_order=1),
                Menu(id=43, parent_id=40, menu_name="费用核对", menu_code="fee-check", permission="statistics:read", menu_type=2, path="/fee-check", component="report/fee-check/index", sort_order=2),
                Menu(id=42, parent_id=40, menu_name="统计看板", menu_code="statistics", permission="statistics:read", menu_type=2, path="/dashboard", component="report/dashboard/index", sort_order=3),
            ]
            db.add_all(menus)
            db.commit()

        # Role-Menu mapping
        if db.query(RoleMenu).count() == 0:
            mappings = [
                # SYS_ADMIN -> all
                (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7), (1, 8),
                (1, 10), (1, 11), (1, 12), (1, 13), (1, 14), (1, 15), (1, 16), (1, 17), (1, 18), (1, 19), (1, 20), (1, 21),
                (1, 30), (1, 31), (1, 40), (1, 41), (1, 42),
                # MEDICAL_TESTER
                (2, 10), (2, 11), (2, 12), (2, 13), (2, 15), (2, 16), (2, 17), (2, 19), (2, 20), (2, 21),
                (2, 30), (2, 31), (2, 40), (2, 41), (2, 42),
                # DEPT_COLLABORATOR
                (3, 10), (3, 15), (3, 20), (3, 21), (3, 40), (3, 41),
                # TEST_LEAD
                (4, 10), (4, 11), (4, 15), (4, 20), (4, 21), (4, 30), (4, 40), (4, 41), (4, 42),
                # OBSERVER
                (5, 40), (5, 41), (5, 42),
            ]
            for role_id, menu_id in mappings:
                db.add(RoleMenu(role_id=role_id, menu_id=menu_id))
            db.commit()

        # Admin user (password: Admin@123)
        if db.query(User).count() == 0:
            admin = User(
                id=1,
                username="admin",
                password_hash=get_password_hash("Admin@123"),
                real_name="系统管理员",
                phone="13800138000",
                dept_id=8,
                status=1,
            )
            db.add(admin)
            db.commit()
            db.add(UserRole(user_id=1, role_id=1))
            db.commit()

        print("数据库初始化完成")
    except Exception as e:
        db.rollback()
        print(f"初始化失败: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_data()
