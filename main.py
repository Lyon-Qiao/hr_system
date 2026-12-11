# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.
from fastapi import FastAPI
import uvicorn
from database import engine,Base
from sqlalchemy import inspect
import model
from api.attendances_api import attendances_router
from api.reports_api import report_router
from api.user_api import user_router
from api.employee_management import employee_management_router
from api.role_api import router as role_router
from api.dept_api import router as dept_router

app = FastAPI(title='智联人事管理系统')
app.include_router(attendances_router,prefix="/api/v1")
app.include_router(report_router,prefix="/api/v1")
app.include_router(user_router,prefix="/api/v1")
app.include_router(role_router,prefix="/api/v1/roles")
app.include_router(employee_management_router,prefix="/api/v1")
app.include_router(dept_router,prefix="/api/v1")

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



