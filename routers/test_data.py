from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from database import get_db
from models import TestData, Department
from schemas.test import TestDataCreate, TestDataOut
from schemas.common import Result, PageResult, PageParams
from dependencies import get_current_user, require_permissions, apply_dept_filter
import json

router = APIRouter(prefix="/api/v1/test-data", tags=["测试数据"])

@router.get("", response_model=Result[PageResult[TestDataOut]])
def list_data(params: PageParams = Depends(), data_type: int = None, dept_id: int = None, db: Session = Depends(get_db), user = Depends(require_permissions("test-data:read"))):
    query = db.query(TestData).filter(TestData.deleted == False)
    query = apply_dept_filter(query, TestData, user, db)
    if data_type:
        query = query.filter(TestData.data_type == data_type)
    if dept_id:
        query = query.filter(TestData.dept_id == dept_id)
    total = query.count()
    items = query.offset((params.pageNum - 1) * params.pageSize).limit(params.pageSize).all()
    out = []
    for item in items:
        dept = db.query(Department).filter(Department.id == item.dept_id).first()
        out.append(TestDataOut(id=item.id, dataType=item.data_type, dataKey=item.data_key, dataName=item.data_name,
                               dataJson=item.data_json, deptId=item.dept_id, deptName=dept.dept_name if dept else None,
                               status=item.status, occupyPlanId=item.occupy_plan_id, occupyTime=item.occupy_time,
                               expireTime=item.expire_time, createTime=str(item.create_time)))
    return Result(data=PageResult(total=total, pages=(total + params.pageSize - 1) // params.pageSize, pageNum=params.pageNum, pageSize=params.pageSize, list=out))

@router.post("", response_model=Result[int])
def create_data(req: TestDataCreate, db: Session = Depends(get_db), user = Depends(require_permissions("test-data:create"))):
    if db.query(TestData).filter(TestData.data_type == req.dataType, TestData.data_key == req.dataKey).first():
        raise HTTPException(status_code=409, detail="该类型下数据标识已存在")
    d = TestData(data_type=req.dataType, data_key=req.dataKey, data_name=req.dataName,
                 data_json=req.dataJson, dept_id=req.deptId, status=1)
    db.add(d)
    db.commit()
    db.refresh(d)
    return Result(data=d.id)

@router.put("/{id}", response_model=Result[bool])
def update_data(id: int, req: TestDataCreate, db: Session = Depends(get_db), user = Depends(require_permissions("test-data:update"))):
    d = db.query(TestData).filter(TestData.id == id, TestData.deleted == False).first()
    if not d:
        raise HTTPException(status_code=404, detail="数据不存在")
    d.data_name = req.dataName
    d.data_json = req.dataJson
    d.expire_time = req.expireTime
    db.commit()
    return Result(data=True)

@router.put("/{id}/occupy", response_model=Result[bool])
def occupy_data(id: int, plan_id: int, db: Session = Depends(get_db), user = Depends(require_permissions("test-data:update"))):
    d = db.query(TestData).filter(TestData.id == id, TestData.deleted == False).first()
    if not d:
        raise HTTPException(status_code=404, detail="数据不存在")
    if d.status == 2:
        raise HTTPException(status_code=409, detail="数据已被占用")
    d.status = 2
    d.occupy_plan_id = plan_id
    from datetime import datetime
    d.occupy_time = datetime.utcnow()
    db.commit()
    return Result(data=True)

@router.put("/{id}/release", response_model=Result[bool])
def release_data(id: int, db: Session = Depends(get_db), user = Depends(require_permissions("test-data:update"))):
    d = db.query(TestData).filter(TestData.id == id, TestData.deleted == False).first()
    if not d:
        raise HTTPException(status_code=404, detail="数据不存在")
    d.status = 1
    d.occupy_plan_id = None
    db.commit()
    return Result(data=True)

@router.get("/export/excel")
def export_excel(data_type: int = None, db: Session = Depends(get_db), user = Depends(require_permissions("test-data:read"))):
    import pandas as pd
    from io import BytesIO
    query = db.query(TestData).filter(TestData.deleted == False)
    query = apply_dept_filter(query, TestData, user, db)
    if data_type:
        query = query.filter(TestData.data_type == data_type)
    items = query.all()
    rows = [{"ID": i.id, "类型": i.data_type, "标识": i.data_key, "名称": i.data_name,
             "科室ID": i.dept_id, "状态": i.status, "创建时间": str(i.create_time)} for i in items]
    df = pd.DataFrame(rows)
    buffer = BytesIO()
    df.to_excel(buffer, index=False, engine="openpyxl")
    buffer.seek(0)
    headers = {"Content-Disposition": "attachment; filename=test_data.xlsx"}
    return Response(content=buffer.getvalue(), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers=headers)

from fastapi import HTTPException
