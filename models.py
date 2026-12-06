from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, JSON, Date, Float, create_engine
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class TimestampMixin:
    create_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted = Column(Boolean, default=False, nullable=False)

class Department(Base, TimestampMixin):
    __tablename__ = "sys_department"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    parent_id = Column(Integer, default=0, nullable=False)
    dept_name = Column(String(64), nullable=False)
    dept_code = Column(String(64), unique=True, nullable=False)
    sort_order = Column(Integer, default=0)
    status = Column(Integer, default=1)

class Role(Base, TimestampMixin):
    __tablename__ = "sys_role"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    role_code = Column(String(64), unique=True, nullable=False)
    role_name = Column(String(64), nullable=False)
    description = Column(String(255))
    data_scope = Column(Integer, default=1, nullable=False)  # 1全部 2本部门 3本部门及子部门 4仅本人
    status = Column(Integer, default=1)

class Menu(Base, TimestampMixin):
    __tablename__ = "sys_menu"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    parent_id = Column(Integer, default=0, nullable=False)
    menu_name = Column(String(64), nullable=False)
    menu_code = Column(String(64), unique=True, nullable=False)
    permission = Column(String(128))
    menu_type = Column(Integer, nullable=False)  # 1目录 2菜单 3按钮
    icon = Column(String(64))
    path = Column(String(128))
    component = Column(String(128))
    sort_order = Column(Integer, default=0)
    status = Column(Integer, default=1)

class User(Base, TimestampMixin):
    __tablename__ = "sys_user"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    real_name = Column(String(64), nullable=False)
    phone = Column(String(20))
    email = Column(String(100))
    avatar = Column(String(255))
    dept_id = Column(Integer, ForeignKey("sys_department.id"), nullable=False)
    status = Column(Integer, default=1)
    last_login_time = Column(DateTime)
    last_login_ip = Column(String(64))
    dept = relationship("Department")

class UserRole(Base):
    __tablename__ = "sys_user_role"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("sys_user.id"), nullable=False)
    role_id = Column(Integer, ForeignKey("sys_role.id"), nullable=False)

class RoleMenu(Base):
    __tablename__ = "sys_role_menu"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    role_id = Column(Integer, ForeignKey("sys_role.id"), nullable=False)
    menu_id = Column(Integer, ForeignKey("sys_menu.id"), nullable=False)

class ProcessDef(Base, TimestampMixin):
    __tablename__ = "biz_process_def"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    process_code = Column(String(64), nullable=False)
    process_name = Column(String(128), nullable=False)
    category = Column(String(64), nullable=False)
    version = Column(String(16), default="v1.0", nullable=False)
    status = Column(Integer, default=0)  # 0草稿 1已发布 2已归档
    description = Column(Text)
    graph_json = Column(Text)
    dept_id = Column(Integer, ForeignKey("sys_department.id"))
    dept = relationship("Department")
    nodes = relationship("ProcessNode", back_populates="process", cascade="all, delete-orphan")

class ProcessNode(Base, TimestampMixin):
    __tablename__ = "biz_process_node"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    process_id = Column(Integer, ForeignKey("biz_process_def.id"), nullable=False)
    node_code = Column(String(64), nullable=False)
    node_name = Column(String(128), nullable=False)
    node_type = Column(Integer, nullable=False)  # 1开始 2任务 3判断 4结束
    dept_id = Column(Integer, ForeignKey("sys_department.id"))
    next_nodes = Column(Text)  # JSON string
    exception_branches = Column(Text)  # JSON string
    description = Column(String(500))
    sort_order = Column(Integer, default=0)
    process = relationship("ProcessDef", back_populates="nodes")
    dept = relationship("Department")

class TestCase(Base, TimestampMixin):
    __tablename__ = "test_case"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    case_code = Column(String(64), unique=True, nullable=False)
    case_name = Column(String(255), nullable=False)
    process_id = Column(Integer, ForeignKey("biz_process_def.id"), nullable=False)
    node_id = Column(Integer, ForeignKey("biz_process_node.id"))
    branch_type = Column(Integer, default=1)  # 1正常 2异常
    test_type = Column(Integer, default=1)  # 1功能 2接口 3UI 4贯通
    priority = Column(Integer, default=2)  # 0P0 1P1 2P2 3P3
    dept_id = Column(Integer, ForeignKey("sys_department.id"), nullable=False)
    precondition = Column(Text)
    test_steps = Column(Text)  # JSON string
    data_requirement = Column(Text)  # JSON string
    status = Column(Integer, default=0)  # 0草稿 1评审中 2已发布 3已废弃
    version = Column(String(16), default="v1.0")
    process = relationship("ProcessDef")
    node = relationship("ProcessNode")
    dept = relationship("Department")

class TestData(Base, TimestampMixin):
    __tablename__ = "test_data"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    data_type = Column(Integer, nullable=False)  # 1患者 2医生 3药品 4检查项目 5收费项目
    data_key = Column(String(128), nullable=False)
    data_name = Column(String(255), nullable=False)
    data_json = Column(Text, nullable=False)  # JSON string
    dept_id = Column(Integer, ForeignKey("sys_department.id"), nullable=False)
    status = Column(Integer, default=1)  # 1可用 2占用中 3已过期 4已冻结
    occupy_plan_id = Column(Integer, ForeignKey("test_plan.id"))
    occupy_time = Column(DateTime)
    expire_time = Column(DateTime)
    dept = relationship("Department")

class TestPlan(Base, TimestampMixin):
    __tablename__ = "test_plan"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    plan_name = Column(String(128), nullable=False)
    plan_code = Column(String(64), unique=True, nullable=False)
    process_id = Column(Integer, ForeignKey("biz_process_def.id"))
    status = Column(Integer, default=0)  # 0待执行 1执行中 2已完成 3已取消
    start_date = Column(Date)
    end_date = Column(Date)
    description = Column(String(500))

class TestTask(Base, TimestampMixin):
    __tablename__ = "test_task"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey("test_plan.id"), nullable=False)
    case_id = Column(Integer, ForeignKey("test_case.id"), nullable=False)
    task_type = Column(Integer, default=1)  # 1普通 2贯通节点
    assignee_id = Column(Integer, ForeignKey("sys_user.id"))
    dept_id = Column(Integer, ForeignKey("sys_department.id"), nullable=False)
    status = Column(Integer, default=0)  # 0待执行 1执行中 2通过 3失败 4阻塞 5跳过
    due_date = Column(DateTime)
    start_time = Column(DateTime)
    finish_time = Column(DateTime)
    pre_task_id = Column(Integer)
    e2e_instance_id = Column(Integer)
    remarks = Column(String(500))
    case = relationship("TestCase")
    assignee = relationship("User")
    dept = relationship("Department")

class TestExecutionLog(Base, TimestampMixin):
    __tablename__ = "test_execution_log"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("test_task.id"), nullable=False)
    plan_id = Column(Integer, ForeignKey("test_plan.id"), nullable=False)
    case_id = Column(Integer, ForeignKey("test_case.id"), nullable=False)
    executor_id = Column(Integer, ForeignKey("sys_user.id"), nullable=False)
    dept_id = Column(Integer, ForeignKey("sys_department.id"), nullable=False)
    execution_time = Column(DateTime, default=datetime.utcnow)
    status = Column(Integer, nullable=False)  # 2通过 3失败 4阻塞 5跳过
    actual_result = Column(Text)
    screenshots = Column(Text)  # JSON string
    logs = Column(Text)
    defect_id = Column(Integer)
    remarks = Column(String(500))
    executor = relationship("User")
    dept = relationship("Department")

class TestReport(Base, TimestampMixin):
    __tablename__ = "test_report"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    report_code = Column(String(64), unique=True, nullable=False)
    report_type = Column(Integer, nullable=False)  # 1计划执行 2流程覆盖 3费用准确 4贯通测试 5综合质量
    plan_id = Column(Integer, ForeignKey("test_plan.id"))
    title = Column(String(255), nullable=False)
    summary_json = Column(Text, nullable=False)
    content_json = Column(Text)
    status = Column(Integer, default=0)  # 0草稿 1已发布
    publish_time = Column(DateTime)
    publisher_id = Column(Integer, ForeignKey("sys_user.id"))
    file_url = Column(String(255))

class SysAuditLog(Base):
    __tablename__ = "sys_audit_log"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer)
    username = Column(String(64))
    operation = Column(String(64), nullable=False)
    method = Column(String(255))
    request_url = Column(String(255))
    request_params = Column(Text)
    response_data = Column(Text)
    ip_address = Column(String(64))
    user_agent = Column(String(500))
    execution_time = Column(Integer)
    status = Column(Integer, default=1)
    error_msg = Column(Text)
    create_time = Column(DateTime, default=datetime.utcnow)
