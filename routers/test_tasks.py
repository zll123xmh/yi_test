from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import TestTask, TestCase, User, Department
from schemas.test import TestTaskCreate, TestTaskOut
from schemas.common import Result, PageResult, PageParams
from dependencies import get_current_user, require_permissions, apply_dept_filter
from datetime import datetime

router = APIRouter(prefix="/api/v1/test-tasks", tags=["测试任务"])

@router.get("", response_model=Result[PageResult[TestTaskOut]])
def list_tasks(params: PageParams = Depends(), plan_id: int = None, db: Session = Depends(get_db), user = Depends(require_permissions("test-task:read"))):
    query = db.query(TestTask).filter(TestTask.deleted == False)
    query = apply_dept_filter(query, TestTask, user, db)
    if plan_id:
        query = query.filter(TestTask.plan_id == plan_id)
    total = query.count()
    items = query.offset((params.pageNum - 1) * params.pageSize).limit(params.pageSize).all()
    out = []
    for item in items:
        case = db.query(TestCase).filter(TestCase.id == item.case_id).first()
        assignee = db.query(User).filter(User.id == item.assignee_id).first()
        dept = db.query(Department).filter(Department.id == item.dept_id).first()
        out.append(TestTaskOut(
            id=item.id, planId=item.plan_id, caseId=item.case_id, caseName=case.case_name if case else None,
            taskType=item.task_type, assigneeId=item.assignee_id, assigneeName=assignee.real_name if assignee else None,
            deptId=item.dept_id, deptName=dept.dept_name if dept else None, status=item.status,
            dueDate=item.due_date, startTime=item.start_time, finishTime=item.finish_time,
            preTaskId=item.pre_task_id, remarks=item.remarks
        ))
    return Result(data=PageResult(total=total, pages=(total + params.pageSize - 1) // params.pageSize, pageNum=params.pageNum, pageSize=params.pageSize, list=out))

@router.post("", response_model=Result[int])
def create_task(req: TestTaskCreate, db: Session = Depends(get_db), user = Depends(require_permissions("test-task:create"))):
    t = TestTask(plan_id=req.planId, case_id=req.caseId, task_type=req.taskType, assignee_id=req.assigneeId,
                 dept_id=req.deptId, status=0, due_date=req.dueDate, pre_task_id=req.preTaskId, remarks=req.remarks)
    db.add(t)
    db.commit()
    db.refresh(t)
    return Result(data=t.id)

@router.put("/{id}/assign/{assignee_id}", response_model=Result[bool])
def assign_task(id: int, assignee_id: int, db: Session = Depends(get_db), user = Depends(require_permissions("test-task:update"))):
    t = db.query(TestTask).filter(TestTask.id == id, TestTask.deleted == False).first()
    if not t:
        raise HTTPException(status_code=404, detail="任务不存在")
    t.assignee_id = assignee_id
    db.commit()
    return Result(data=True)

@router.put("/{id}/status/{status}", response_model=Result[bool])
def update_task_status(id: int, status: int, db: Session = Depends(get_db), user = Depends(require_permissions("test-task:update"))):
    t = db.query(TestTask).filter(TestTask.id == id, TestTask.deleted == False).first()
    if not t:
        raise HTTPException(status_code=404, detail="任务不存在")
    t.status = status
    if status == 1:
        t.start_time = datetime.utcnow()
    if status in (2, 3, 5):
        t.finish_time = datetime.utcnow()
    db.commit()
    return Result(data=True)

from fastapi import HTTPException
