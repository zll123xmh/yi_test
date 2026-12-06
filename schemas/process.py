from pydantic import BaseModel, Field
from typing import List, Optional

class ProcessNodeCreate(BaseModel):
    nodeCode: str = Field(..., min_length=1)
    nodeName: str = Field(..., min_length=1)
    nodeType: int = Field(..., ge=1, le=4)
    deptId: Optional[int] = None
    nextNodes: Optional[str] = None
    exceptionBranches: Optional[str] = None
    description: Optional[str] = None
    sortOrder: int = 0

class ProcessNodeOut(BaseModel):
    id: int
    nodeCode: str
    nodeName: str
    nodeType: int
    deptId: Optional[int] = None
    nextNodes: Optional[str] = None
    exceptionBranches: Optional[str] = None
    description: Optional[str] = None
    sortOrder: int

class ProcessDefCreate(BaseModel):
    processCode: str = Field(..., min_length=1)
    processName: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1)
    version: str = "v1.0"
    description: Optional[str] = None
    graphJson: Optional[str] = None
    deptId: Optional[int] = None
    nodes: List[ProcessNodeCreate] = []

class ProcessDefOut(BaseModel):
    id: int
    processCode: str
    processName: str
    category: str
    version: str
    status: int
    description: Optional[str] = None
    graphJson: Optional[str] = None
    deptId: Optional[int] = None
    createTime: Optional[str] = None
    nodes: List[ProcessNodeOut] = []

class ProcessDefQuery(BaseModel):
    keyword: Optional[str] = None
    category: Optional[str] = None
    status: Optional[int] = None
