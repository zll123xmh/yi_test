from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import ProcessDef, ProcessNode, Department
from schemas.process import ProcessDefCreate, ProcessDefOut, ProcessNodeOut, ProcessDefQuery
from schemas.common import Result, PageResult, PageParams
from dependencies import get_current_user, require_permissions, apply_dept_filter
from typing import List

router = APIRouter(prefix="/api/v1/processes", tags=["业务流程库"])

@router.get("", response_model=Result[PageResult[ProcessDefOut]])
def list_processes(params: PageParams = Depends(), category: str = None, keyword: str = None, db: Session = Depends(get_db), user = Depends(require_permissions("process:read"))):
    query = db.query(ProcessDef).filter(ProcessDef.deleted == False)
    query = apply_dept_filter(query, ProcessDef, user, db)
    if category:
        query = query.filter(ProcessDef.category == category)
    if keyword:
        query = query.filter((ProcessDef.process_name.contains(keyword)) | (ProcessDef.process_code.contains(keyword)))
    total = query.count()
    items = query.order_by(ProcessDef.create_time.desc()).offset((params.pageNum - 1) * params.pageSize).limit(params.pageSize).all()
    out = []
    for item in items:
        nodes = db.query(ProcessNode).filter(ProcessNode.process_id == item.id, ProcessNode.deleted == False).order_by(ProcessNode.sort_order).all()
        out.append(ProcessDefOut(
            id=item.id, processCode=item.process_code, processName=item.process_name, category=item.category,
            version=item.version, status=item.status, description=item.description, graphJson=item.graph_json,
            deptId=item.dept_id, createTime=str(item.create_time),
            nodes=[ProcessNodeOut(id=n.id, nodeCode=n.node_code, nodeName=n.node_name, nodeType=n.node_type,
                                  deptId=n.dept_id, nextNodes=n.next_nodes, exceptionBranches=n.exception_branches,
                                  description=n.description, sortOrder=n.sort_order) for n in nodes]
        ))
    return Result(data=PageResult(total=total, pages=(total + params.pageSize - 1) // params.pageSize, pageNum=params.pageNum, pageSize=params.pageSize, list=out))

@router.get("/{id}", response_model=Result[ProcessDefOut])
def get_process(id: int, db: Session = Depends(get_db), user = Depends(require_permissions("process:read"))):
    item = db.query(ProcessDef).filter(ProcessDef.id == id, ProcessDef.deleted == False).first()
    if not item:
        raise HTTPException(status_code=404, detail="流程不存在")
    nodes = db.query(ProcessNode).filter(ProcessNode.process_id == item.id, ProcessNode.deleted == False).order_by(ProcessNode.sort_order).all()
    return Result(data=ProcessDefOut(
        id=item.id, processCode=item.process_code, processName=item.process_name, category=item.category,
        version=item.version, status=item.status, description=item.description, graphJson=item.graph_json,
        deptId=item.dept_id, createTime=str(item.create_time),
        nodes=[ProcessNodeOut(id=n.id, nodeCode=n.node_code, nodeName=n.node_name, nodeType=n.node_type,
                              deptId=n.dept_id, nextNodes=n.next_nodes, exceptionBranches=n.exception_branches,
                              description=n.description, sortOrder=n.sort_order) for n in nodes]
    ))

@router.post("", response_model=Result[int])
def create_process(req: ProcessDefCreate, db: Session = Depends(get_db), user = Depends(require_permissions("process:create"))):
    if db.query(ProcessDef).filter(ProcessDef.process_code == req.processCode, ProcessDef.version == req.version).first():
        raise HTTPException(status_code=409, detail="流程编码与版本已存在")
    p = ProcessDef(process_code=req.processCode, process_name=req.processName, category=req.category,
                   version=req.version, description=req.description, graph_json=req.graphJson, dept_id=req.deptId, status=0)
    db.add(p)
    db.commit()
    db.refresh(p)
    for n in req.nodes:
        db.add(ProcessNode(process_id=p.id, node_code=n.nodeCode, node_name=n.nodeName, node_type=n.nodeType,
                           dept_id=n.deptId, next_nodes=n.nextNodes, exception_branches=n.exceptionBranches,
                           description=n.description, sort_order=n.sortOrder))
    db.commit()
    return Result(data=p.id)

@router.put("/{id}", response_model=Result[bool])
def update_process(id: int, req: ProcessDefCreate, db: Session = Depends(get_db), user = Depends(require_permissions("process:update"))):
    p = db.query(ProcessDef).filter(ProcessDef.id == id, ProcessDef.deleted == False).first()
    if not p:
        raise HTTPException(status_code=404, detail="流程不存在")
    if p.status == 1:
        raise HTTPException(status_code=422, detail="已发布流程不允许直接修改，请创建新版本")
    p.process_name = req.processName
    p.category = req.category
    p.description = req.description
    p.graph_json = req.graphJson
    p.dept_id = req.deptId
    db.commit()
    db.query(ProcessNode).filter(ProcessNode.process_id == id).update({"deleted": True})
    for n in req.nodes:
        db.add(ProcessNode(process_id=id, node_code=n.nodeCode, node_name=n.nodeName, node_type=n.nodeType,
                           dept_id=n.deptId, next_nodes=n.nextNodes, exception_branches=n.exceptionBranches,
                           description=n.description, sort_order=n.sortOrder))
    db.commit()
    return Result(data=True)

@router.put("/{id}/publish", response_model=Result[bool])
def publish_process(id: int, db: Session = Depends(get_db), user = Depends(require_permissions("process:update"))):
    p = db.query(ProcessDef).filter(ProcessDef.id == id, ProcessDef.deleted == False).first()
    if not p:
        raise HTTPException(status_code=404, detail="流程不存在")
    p.status = 1
    db.commit()
    return Result(data=True)

@router.delete("/{id}", response_model=Result[bool])
def delete_process(id: int, db: Session = Depends(get_db), user = Depends(require_permissions("process:delete"))):
    p = db.query(ProcessDef).filter(ProcessDef.id == id, ProcessDef.deleted == False).first()
    if not p:
        raise HTTPException(status_code=404, detail="流程不存在")
    p.deleted = True
    db.commit()
    return Result(data=True)

from fastapi import HTTPException
