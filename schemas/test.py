from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class TestCaseCreate(BaseModel):
    caseCode: str = Field(..., min_length=1)
    caseName: str = Field(..., min_length=1)
    processId: int
    nodeId: Optional[int] = None
    branchType: int = 1
    testType: int = 1
    priority: int = 2
    deptId: int
    precondition: Optional[str] = None
    testSteps: Optional[str] = None
    dataRequirement: Optional[str] = None

class TestCaseOut(BaseModel):
    id: int
    caseCode: str
    caseName: str
    processId: int
    processName: Optional[str] = None
    nodeId: Optional[int] = None
    nodeName: Optional[str] = None
    branchType: int
    testType: int
    priority: int
    deptId: int
    deptName: Optional[str] = None
    precondition: Optional[str] = None
    testSteps: Optional[str] = None
    dataRequirement: Optional[str] = None
    status: int
    version: str
    createTime: Optional[str] = None

class TestCaseQuery(BaseModel):
    keyword: Optional[str] = None
    processId: Optional[int] = None
    branchType: Optional[int] = None
    priority: Optional[int] = None
    status: Optional[int] = None
    deptId: Optional[int] = None

class TestDataCreate(BaseModel):
    dataType: int = Field(..., ge=1, le=5)
    dataKey: str = Field(..., min_length=1)
    dataName: str = Field(..., min_length=1)
    dataJson: str = "{}"
    deptId: int
    expireTime: Optional[datetime] = None

class TestDataOut(BaseModel):
    id: int
    dataType: int
    dataKey: str
    dataName: str
    dataJson: str
    deptId: int
    deptName: Optional[str] = None
    status: int
    occupyPlanId: Optional[int] = None
    occupyTime: Optional[datetime] = None
    expireTime: Optional[datetime] = None
    createTime: Optional[str] = None

class TestTaskCreate(BaseModel):
    planId: int
    caseId: int
    taskType: int = 1
    assigneeId: Optional[int] = None
    deptId: int
    dueDate: Optional[datetime] = None
    preTaskId: Optional[int] = None
    remarks: Optional[str] = None

class TestTaskOut(BaseModel):
    id: int
    planId: int
    caseId: int
    caseName: Optional[str] = None
    taskType: int
    assigneeId: Optional[int] = None
    assigneeName: Optional[str] = None
    deptId: int
    deptName: Optional[str] = None
    status: int
    dueDate: Optional[datetime] = None
    startTime: Optional[datetime] = None
    finishTime: Optional[datetime] = None
    preTaskId: Optional[int] = None
    remarks: Optional[str] = None

class ExecutionSubmit(BaseModel):
    taskId: int
    status: int = Field(..., ge=2, le=5)
    actualResult: Optional[str] = None
    screenshots: Optional[List[str]] = None
    logs: Optional[str] = None
    defectId: Optional[int] = None
    remarks: Optional[str] = None

class ExecutionLogOut(BaseModel):
    id: int
    taskId: int
    planId: int
    caseId: int
    caseName: Optional[str] = None
    executorId: int
    executorName: Optional[str] = None
    deptId: int
    executionTime: datetime
    status: int
    actualResult: Optional[str] = None
    screenshots: Optional[str] = None
    logs: Optional[str] = None
    defectId: Optional[int] = None
    remarks: Optional[str] = None

class ReportGenerate(BaseModel):
    reportType: int = Field(..., ge=1, le=5)
    planId: Optional[int] = None
    title: str = Field(..., min_length=1)

class ReportOut(BaseModel):
    id: int
    reportCode: str
    reportType: int
    planId: Optional[int] = None
    title: str
    summaryJson: str
    contentJson: Optional[str] = None
    status: int
    publishTime: Optional[datetime] = None
    publisherId: Optional[int] = None
    fileUrl: Optional[str] = None
    createTime: Optional[str] = None
