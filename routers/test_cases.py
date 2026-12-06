from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import TestCase, ProcessDef, ProcessNode, Department
from schemas.test import TestCaseCreate, TestCaseOut, TestCaseQuery
from schemas.common import Result, PageResult, PageParams
from dependencies import get_current_user, require_permissions, apply_dept_filter
from typing import List

router = APIRouter(prefix="/api/v1/test-cases", tags=["测试用例"])

@router.get("", response_model=Result[PageResult[TestCaseOut]])
def list_cases(params: PageParams = Depends(), query: TestCaseQuery = Depends(), db: Session = Depends(get_db), user = Depends(require_permissions("test-case:read"))):
    q = db.query(TestCase).filter(TestCase.deleted == False)
    q = apply_dept_filter(q, TestCase, user, db)
    if query.keyword:
        q = q.filter((TestCase.case_name.contains(query.keyword)) | (TestCase.case_code.contains(query.keyword)))
    if query.processId:
        q = q.filter(TestCase.process_id == query.processId)
    if query.branchType is not None:
        q = q.filter(TestCase.branch_type == query.branchType)
    if query.priority is not None:
        q = q.filter(TestCase.priority == query.priority)
    if query.status is not None:
        q = q.filter(TestCase.status == query.status)
    total = q.count()
    items = q.order_by(TestCase.create_time.desc()).offset((params.pageNum - 1) * params.pageSize).limit(params.pageSize).all()
    out = []
    for item in items:
        proc = db.query(ProcessDef).filter(ProcessDef.id == item.process_id).first()
        node = db.query(ProcessNode).filter(ProcessNode.id == item.node_id).first()
        dept = db.query(Department).filter(Department.id == item.dept_id).first()
        out.append(TestCaseOut(
            id=item.id, caseCode=item.case_code, caseName=item.case_name, processId=item.process_id,
            processName=proc.process_name if proc else None, nodeId=item.node_id,
            nodeName=node.node_name if node else None, branchType=item.branch_type, testType=item.test_type,
            priority=item.priority, deptId=item.dept_id, deptName=dept.dept_name if dept else None,
            precondition=item.precondition, testSteps=item.test_steps, dataRequirement=item.data_requirement,
            status=item.status, version=item.version, createTime=str(item.create_time)
        ))
    return Result(data=PageResult(total=total, pages=(total + params.pageSize - 1) // params.pageSize, pageNum=params.pageNum, pageSize=params.pageSize, list=out))

@router.get("/{id}", response_model=Result[TestCaseOut])
def get_case(id: int, db: Session = Depends(get_db), user = Depends(require_permissions("test-case:read"))):
    item = db.query(TestCase).filter(TestCase.id == id, TestCase.deleted == False).first()
    if not item:
        raise HTTPException(status_code=404, detail="用例不存在")
    proc = db.query(ProcessDef).filter(ProcessDef.id == item.process_id).first()
    node = db.query(ProcessNode).filter(ProcessNode.id == item.node_id).first()
    dept = db.query(Department).filter(Department.id == item.dept_id).first()
    return Result(data=TestCaseOut(
        id=item.id, caseCode=item.case_code, caseName=item.case_name, processId=item.process_id,
        processName=proc.process_name if proc else None, nodeId=item.node_id,
        nodeName=node.node_name if node else None, branchType=item.branch_type, testType=item.test_type,
        priority=item.priority, deptId=item.dept_id, deptName=dept.dept_name if dept else None,
        precondition=item.precondition, testSteps=item.test_steps, dataRequirement=item.data_requirement,
        status=item.status, version=item.version, createTime=str(item.create_time)
    ))

@router.post("", response_model=Result[int])
def create_case(req: TestCaseCreate, db: Session = Depends(get_db), user = Depends(require_permissions("test-case:create"))):
    if db.query(TestCase).filter(TestCase.case_code == req.caseCode).first():
        raise HTTPException(status_code=409, detail="用例编号已存在")
    tc = TestCase(case_code=req.caseCode, case_name=req.caseName, process_id=req.processId, node_id=req.nodeId,
                  branch_type=req.branchType, test_type=req.testType, priority=req.priority, dept_id=req.deptId,
                  precondition=req.precondition, test_steps=req.testSteps, data_requirement=req.dataRequirement, status=0, version="v1.0")
    db.add(tc)
    db.commit()
    db.refresh(tc)
    return Result(data=tc.id)

@router.put("/{id}", response_model=Result[bool])
def update_case(id: int, req: TestCaseCreate, db: Session = Depends(get_db), user = Depends(require_permissions("test-case:update"))):
    tc = db.query(TestCase).filter(TestCase.id == id, TestCase.deleted == False).first()
    if not tc:
        raise HTTPException(status_code=404, detail="用例不存在")
    tc.case_name = req.caseName
    tc.process_id = req.processId
    tc.node_id = req.nodeId
    tc.branch_type = req.branchType
    tc.test_type = req.testType
    tc.priority = req.priority
    tc.dept_id = req.deptId
    tc.precondition = req.precondition
    tc.test_steps = req.testSteps
    tc.data_requirement = req.dataRequirement
    db.commit()
    return Result(data=True)

@router.delete("/{id}", response_model=Result[bool])
def delete_case(id: int, db: Session = Depends(get_db), user = Depends(require_permissions("test-case:delete"))):
    tc = db.query(TestCase).filter(TestCase.id == id, TestCase.deleted == False).first()
    if not tc:
        raise HTTPException(status_code=404, detail="用例不存在")
    tc.deleted = True
    db.commit()
    return Result(data=True)

from fastapi import HTTPException
