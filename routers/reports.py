from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import TestReport
from schemas.test import ReportGenerate, ReportOut
from schemas.common import Result, PageResult, PageParams
from dependencies import get_current_user, require_permissions
from datetime import datetime
import json

router = APIRouter(prefix="/api/v1/reports", tags=["测试报告"])

@router.get("", response_model=Result[PageResult[ReportOut]])
def list_reports(params: PageParams = Depends(), report_type: int = None, db: Session = Depends(get_db), user = Depends(require_permissions("report:read"))):
    query = db.query(TestReport).filter(TestReport.deleted == False)
    if report_type:
        query = query.filter(TestReport.report_type == report_type)
    total = query.count()
    items = query.order_by(TestReport.create_time.desc()).offset((params.pageNum - 1) * params.pageSize).limit(params.pageSize).all()
    out = [ReportOut(id=r.id, reportCode=r.report_code, reportType=r.report_type, planId=r.plan_id, title=r.title,
                     summaryJson=r.summary_json, contentJson=r.content_json, status=r.status,
                     publishTime=r.publish_time, publisherId=r.publisher_id, fileUrl=r.file_url,
                     createTime=str(r.create_time)) for r in items]
    return Result(data=PageResult(total=total, pages=(total + params.pageSize - 1) // params.pageSize, pageNum=params.pageNum, pageSize=params.pageSize, list=out))

@router.get("/{id}", response_model=Result[ReportOut])
def get_report(id: int, db: Session = Depends(get_db), user = Depends(require_permissions("report:read"))):
    r = db.query(TestReport).filter(TestReport.id == id, TestReport.deleted == False).first()
    if not r:
        raise HTTPException(status_code=404, detail="报告不存在")
    return Result(data=ReportOut(id=r.id, reportCode=r.report_code, reportType=r.report_type, planId=r.plan_id, title=r.title,
                                 summaryJson=r.summary_json, contentJson=r.content_json, status=r.status,
                                 publishTime=r.publish_time, publisherId=r.publisher_id, fileUrl=r.file_url,
                                 createTime=str(r.create_time)))

@router.post("", response_model=Result[int])
def generate_report(req: ReportGenerate, db: Session = Depends(get_db), user = Depends(require_permissions("report:create"))):
    import uuid
    summary = {"generatedAt": datetime.utcnow().isoformat(), "generator": user.id, "title": req.title}
    r = TestReport(report_code="RPT-" + uuid.uuid4().hex[:8].upper(), report_type=req.reportType, plan_id=req.planId,
                   title=req.title, summary_json=json.dumps(summary), content_json="{}", status=0)
    db.add(r)
    db.commit()
    db.refresh(r)
    return Result(data=r.id)

@router.put("/{id}/publish", response_model=Result[bool])
def publish_report(id: int, db: Session = Depends(get_db), user = Depends(require_permissions("report:update"))):
    r = db.query(TestReport).filter(TestReport.id == id, TestReport.deleted == False).first()
    if not r:
        raise HTTPException(status_code=404, detail="报告不存在")
    r.status = 1
    r.publish_time = datetime.utcnow()
    r.publisher_id = user.id
    db.commit()
    return Result(data=True)

from fastapi import HTTPException
