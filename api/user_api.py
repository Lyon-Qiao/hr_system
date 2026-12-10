from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException,Query
from sqlalchemy.orm import Session
from schema.users_request import SalaryCreate, SalaryQuery
from Dao.user_dao import get_employee, salary_entry, create_salary, combined_query, put_salary, del_salary, \
    summary_salary
from database import get_db

user_router = APIRouter()
# router2 = APIRouter()
# router3 = APIRouter()
# router4 = APIRouter()
# router5 = APIRouter()
@user_router.post("/salaries",tags=["salaries"])
def input_salaries(payload: SalaryCreate, db: Session = Depends(get_db)):
    emp = get_employee(payload.employee_id, db)
    if not emp:
        raise HTTPException(status_code=400, detail={"code": 4004, "msg": "员工不存在"})

    if payload.amount < 0:
        raise HTTPException(status_code=400, detail={"code": 4222, "msg": "金额非法"})

    try:
        input_datetime = datetime.strptime(payload.month, "%Y-%m").date()  # 只取年份和月份
    except ValueError:
        raise HTTPException(status_code=400, detail={"code": 4222, "msg": "月份格式非法"})
    today = datetime.now().date()
    if input_datetime > today:
        raise HTTPException(status_code=400, detail={"code": 4222, "msg":"不能输入未来年月"})
    if salary_entry(payload.employee_id, payload.month, db):
        raise HTTPException(status_code=400, detail={"code": 4009, "msg": "该员工当月已录入"})

    try:
        new_salary = create_salary(
            emp_id=payload.employee_id,
            dept_id=emp.dept_id,
            month=payload.month,
            amount=payload.amount,
            db=db
        )
    except Exception:
        db.rollback()
        raise

    return {
        "code": 2000,
        "detail": "录入成功",
        "data": {
            "id": new_salary.id,
            "employee_id": new_salary.employee_id,
            "department_id": new_salary.department_id,
            "month": new_salary.month,
            "monthly_amount": new_salary.monthly_amount
        }
    }
@user_router.get("/salaries",tags=["salaries"])
def get_salaries(query: SalaryQuery = Depends(), db: Session = Depends(get_db)):
    lst_data, total, total_amount = combined_query(query, db)
    if lst_data is None:
        raise HTTPException(status_code=400, detail={"code":4222,"msg":"区间非法（下限大于上限）"})

    items = []
    for item in lst_data:
        items.append({
            "id": item.id,
            "employee_id": item.employee_id,
            "department_id": item.department_id,
            "month": item.month,
            "monthly_amount": item.monthly_amount
        })

    return {
        "code": 2000,
        "detail": "查询成功",
        "page": query.page,
        "page_size": query.page_size,
        "total": total,
        "total_amount": total_amount,
        "items": items
    }
@user_router.patch('/salaries/{id}',tags=["salaries"])
def change_salary(id:int,amount:int,mount,db: Session = Depends(get_db)):
    if amount < 0:
        raise HTTPException(status_code=400, detail={"code": 4222, "msg": "金额非法"})
    row = put_salary(id, amount, mount,db)
    if row is None:
        raise HTTPException(status_code=400, detail={"code": 4004, "msg": "薪资记录不存在"})
    return {
        "code": 2000,
        "detail":"金额修改成功",
        "data":{
            "id":row.id,
            "employee_id": row.employee_id,
            "department_id": row.department_id,
            "month": row.month,
            "monthly_amount": row.monthly_amount
            }
    }
@user_router.delete('/salaries/{id}',tags=["salaries"])
def delete_salary(query: SalaryQuery = Depends(), db: Session = Depends(get_db)):
    rows = del_salary(query, db)
    if rows is None:
        raise HTTPException(status_code=400, detail={"code": 4222, "msg": "金额区间非法"})
    return {
        "code": 2000,
        "detail": f"成功删除 {rows} 条记录",
        "deleted": 'true'
    }
@user_router.get('/salaries/summary',tags=["salaries"])
def salary_summary(
    month: str | None = None,
    department_id: int = Query(...),
    db: Session = Depends(get_db)
):
    # 前端传了 month 才校验格式；没传就自动用当月
    if month is not None:
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            raise HTTPException(status_code=400, detail={"code": 4222, "msg": "月份格式非法"})

    data = summary_salary(db, month, department_id)
    return {
        "code": 2000,
        "detail": "汇总成功",
        "data": data
    }



