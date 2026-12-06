from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from database import get_db
from models import TestTask, TestExecutionLog, TestCase, TestPlan, ProcessDef, ProcessNode
from schemas.statistics import DashboardOut
from schemas.common import Result
from dependencies import get_current_user, require_permissions
from typing import List, Dict, Any
import json
import random
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/v1/statistics", tags=["统计报表"])

@router.get("/dashboard", response_model=Result[DashboardOut])
def dashboard(db: Session = Depends(get_db), user = Depends(require_permissions("statistics:read"))):
    # KPI Cards
    active_plans = db.query(TestPlan).filter(TestPlan.status == 1, TestPlan.deleted == False).count()
    weekly_execs = db.query(TestExecutionLog).filter(TestExecutionLog.deleted == False).count()
    pending_defects = db.query(TestExecutionLog).filter(TestExecutionLog.defect_id.isnot(None), TestExecutionLog.deleted == False).count()

    kpi = {
        "activePlans": active_plans,
        "weeklyExecutions": weekly_execs,
        "pendingDefects": pending_defects,
        "feeAccuracyRate": 100.0
    }

    # Execution trend (last 30 days mock / real)
    trend: List[Dict[str, Any]] = []
    for i in range(29, -1, -1):
        day = datetime.utcnow() - timedelta(days=i)
        date_str = day.strftime("%Y-%m-%d")
        # Query real counts for the day
        start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        pass_count = db.query(TestExecutionLog).filter(TestExecutionLog.execution_time >= start, TestExecutionLog.execution_time < end, TestExecutionLog.status == 2).count()
        fail_count = db.query(TestExecutionLog).filter(TestExecutionLog.execution_time >= start, TestExecutionLog.execution_time < end, TestExecutionLog.status == 3).count()
        block_count = db.query(TestExecutionLog).filter(TestExecutionLog.execution_time >= start, TestExecutionLog.execution_time < end, TestExecutionLog.status == 4).count()
        trend.append({"date": date_str, "pass": pass_count, "fail": fail_count, "block": block_count})

    # Dept distribution
    from sqlalchemy import func
    from models import Department
    dept_stats = db.query(Department.dept_name, func.count(TestTask.id)).outerjoin(TestTask, Department.id == TestTask.dept_id).filter(TestTask.deleted == False).group_by(Department.id).all()
    dept_dist = [{"deptName": d[0] or "未知", "total": d[1] or 0} for d in dept_stats]

    # Coverage radar
    categories = ["门诊流程", "住院流程", "药房流程", "医技流程"]
    radar = {}
    for cat in categories:
        proc = db.query(ProcessDef).filter(ProcessDef.category == cat, ProcessDef.deleted == False).first()
        if proc:
            total_nodes = db.query(ProcessNode).filter(ProcessNode.process_id == proc.id, ProcessNode.deleted == False).count()
            tested_nodes = db.query(TestCase).filter(TestCase.process_id == proc.id, TestCase.deleted == False).distinct(TestCase.node_id).count()
            radar[cat] = round((tested_nodes / total_nodes * 100) if total_nodes > 0 else 0, 1)
        else:
            radar[cat] = 0

    # Defect distribution
    severe = db.query(TestExecutionLog).filter(TestExecutionLog.defect_id.isnot(None), TestExecutionLog.deleted == False).count()
    defect_dist = [{"name": "有缺陷", "value": severe}, {"name": "无缺陷", "value": weekly_execs - severe}]

    return Result(data=DashboardOut(kpiCards=kpi, executionTrend=trend, deptDistribution=dept_dist, coverageRadar=radar, defectDistribution=defect_dist))

@router.get("/export/csv")
def export_csv(report_type: str = "tasks", db: Session = Depends(get_db), user = Depends(require_permissions("statistics:read"))):
    import csv
    from io import StringIO
    output = StringIO()
    writer = csv.writer(output)
    if report_type == "tasks":
        writer.writerow(["任务ID", "计划ID", "用例ID", "执行人ID", "科室ID", "状态", "截止时间"])
        tasks = db.query(TestTask).filter(TestTask.deleted == False).all()
        for t in tasks:
            writer.writerow([t.id, t.plan_id, t.case_id, t.assignee_id, t.dept_id, t.status, t.due_date])
    else:
        writer.writerow(["执行ID", "任务ID", "计划ID", "执行人ID", "状态", "执行时间"])
        logs = db.query(TestExecutionLog).filter(TestExecutionLog.deleted == False).all()
        for l in logs:
            writer.writerow([l.id, l.task_id, l.plan_id, l.executor_id, l.status, l.execution_time])
    output.seek(0)
    headers = {"Content-Disposition": f"attachment; filename={report_type}.csv"}
    return Response(content=output.getvalue(), media_type="text/csv; charset=utf-8", headers=headers)
