# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, module names, and/or symbols.
from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
import uvicorn
from pathlib import Path
from database import engine,Base
from sqlalchemy import inspect
import model
from api.attendances_api import attendances_router
from api.reports_api import report_router
from api.user_api import user_router
from api.employee_management import employee_management_router
from api.role_api import router as role_router
from api.dept_api import router as dept_router

app = FastAPI(
    title='智联人事管理系统',
    description='面向企业内部人事场景的后端服务，覆盖员工、角色、部门、薪资、考勤与报表六个模块。'
                '所有接口统一返回 {code, message, data}：code=2000 表示成功，'
                '4004 资源不存在、4009 唯一约束冲突、4222 参数非法，服务器错误返回 HTTP 500。',
    openapi_tags=[
        {"name": "员工管理", "description": "员工档案的建档、查询、更新与软归档"},
        {"name": "角色管理", "description": "业务角色的维护与分配校验"},
        {"name": "部门管理", "description": "部门维护，以及部门维度的薪资与考勤摘要"},
        {"name": "薪资管理", "description": "月度薪资的录入、查询、更正、删除与汇总"},
        {"name": "考勤管理", "description": "考勤录入、明细查询、状态更正与删除"},
        {"name": "报表与看板", "description": "人事概览、部门分布、人力成本与考勤统计"},
    ],
)

# ---------- 统一异常响应：{code, message, data} ----------
HTTP_CODE_MAP = {400: 4222, 404: 4004, 409: 4009, 422: 4222}

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=200,
        content={
            "code": 4222,
            "message": "参数非法",
            "data": jsonable_encoder(exc.errors()),
        },
    )

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code >= 500:
        return JSONResponse(
            status_code=500,
            content={"code": 5000, "message": "服务器内部错误", "data": None},
        )
    code = HTTP_CODE_MAP.get(exc.status_code, 4222)
    message = str(exc.detail)
    if exc.status_code == 404 and message == "Not Found":
        message = "接口不存在"
    elif exc.status_code == 405 and message == "Method Not Allowed":
        message = "请求方法不允许"
    return JSONResponse(
        status_code=200,
        content={"code": code, "message": message, "data": None},
    )

@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"code": 5000, "message": "服务器内部错误", "data": None},
    )


app.include_router(attendances_router,prefix="/api/v1")
app.include_router(report_router,prefix="/api/v1")
app.include_router(user_router,prefix="/api/v1")
app.include_router(role_router,prefix="/api/v1/roles")
app.include_router(employee_management_router,prefix="/api/v1")
app.include_router(dept_router,prefix="/api/v1")

# ---------- 前端页面（原生 HTML/CSS/JS，由 FastAPI 直接托管） ----------
BASE_DIR = Path(__file__).resolve().parent
app.mount("/ui", StaticFiles(directory=BASE_DIR / "ui", html=True), name="ui")

@app.get("/", include_in_schema=False)
def index():
    return RedirectResponse(url="/ui/")

def init_db():
    inspector = inspect(engine)
    # 获取数据库中已经存在的表名列表
    existing_tables = inspector.get_table_names()
    # 获取所有在代码中定义的模型表名
    # Base.metadata.tables 是一个字典，键就是表名
    all_defined_tables = Base.metadata.tables.keys()
    print("========== 开始检查数据库 ==========")
    for table_name in all_defined_tables:
        if table_name in existing_tables:
            print(f"[已存在] 表 '{table_name}' 已在数据库中，跳过创建。")
        else:
            print(f"[创建中] 表 '{table_name}' 不存在，即将创建。")

    Base.metadata.create_all(bind=engine)
    print("========== 数据库检查/建表完成 ==========\n")

if __name__ == '__main__':
    # 创建表
    init_db()
    uvicorn.run('main:app', host='localhost', port=8005)
