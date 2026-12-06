from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import TestExecutionLog, TestCase, User, Department
from schemas.test import ExecutionSubmit, ExecutionLogOut
from schemas.common import Result, PageResult, PageParams
from dependencies import get_current_user, require_permissions, apply_dept_filter
import json

router = APIRouter(prefix="/api/v1/executions", tags=["测试执行"])

@router.get("", response_model=Result[PageResult[ExecutionLogOut]])
def list_logs(params: PageParams = Depends(), plan_id: int = None, db: Session = Depends(get_db), user = Depends(require_permissions("execution:read"))):
    query = db.query(TestExecutionLog).filter(TestExecutionLog.deleted == False)
    query = apply_dept_filter(query, TestExecutionLog, user, db)
    if plan_id:
        query = query.filter(TestExecutionLog.plan_id == plan_id)
    total = query.count()
    items = query.order_by(TestExecutionLog.execution_time.desc()).offset((params.pageNum - 1) * params.pageSize).limit(params.pageSize).all()
    out = []
    for item in items:
        case = db.query(TestCase).filter(TestCase.id == item.case_id).first()
        executor = db.query(User).filter(User.id == item.executor_id).first()
        dept = db.query(Department).filter(Department.id == item.dept_id).first()
        out.append(ExecutionLogOut(
            id=item.id, taskId=item.task_id, planId=item.plan_id, caseId=item.case_id,
            caseName=case.case_name if case else None, executorId=item.executor_id,
            executorName=executor.real_name if executor else None, deptId=item.dept_id,
            executionTime=item.execution_time, status=item.status, actualResult=item.actual_result,
            screenshots=item.screenshots, logs=item.logs, defectId=item.defect_id, remarks=item.remarks
        ))
    return Result(data=PageResult(total=total, pages=(total + params.pageSize - 1) // params.pageSize, pageNum=params.pageNum, pageSize=params.pageSize, list=out))

@router.post("", response_model=Result[int])
def submit_execution(req: ExecutionSubmit, db: Session = Depends(get_db), user = Depends(require_permissions("execution:create"))):
    from models import TestTask
    task = db.query(TestTask).filter(TestTask.id == req.taskId).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    log = TestExecutionLog(
        task_id=req.taskId, plan_id=task.plan_id, case_id=task.case_id, executor_id=user.id,
        dept_id=task.dept_id, status=req.status, actual_result=req.actualResult,
        screenshots=json.dumps(req.screenshots) if req.screenshots else None,
        logs=req.logs, defect_id=req.defectId, remarks=req.remarks
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    # Update task status
    task.status = req.status
    if req.status in (2, 3, 5):
        from datetime import datetime
        task.finish_time = datetime.utcnow()
    db.commit()
    return Result(data=log.id)

from fastapi import HTTPException
