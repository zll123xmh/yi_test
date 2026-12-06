from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import init_db
from database import engine, Base

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db.init_data()
    yield

app = FastAPI(
    title="医疗HIS系统测试管理平台",
    description="基于FastAPI + SQLAlchemy + SQLite的医疗HIS系统测试管理平台后端服务",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"code": 500, "message": str(exc), "data": None}
    )

# 注册路由
from routers import auth, users, roles, processes, test_cases, test_data, test_tasks, executions, reports, statistics

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(roles.router)
app.include_router(processes.router)
app.include_router(test_cases.router)
app.include_router(test_data.router)
app.include_router(test_tasks.router)
app.include_router(executions.router)
app.include_router(reports.router)
app.include_router(statistics.router)

@app.get("/")
def root():
    return {"message": "医疗HIS系统测试管理平台 API 服务运行中", "docs": "/docs"}

@app.get("/actuator/health")
def health():
    return {"status": "UP"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
