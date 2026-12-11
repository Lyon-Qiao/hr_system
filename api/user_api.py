from datetime import datetime
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session
from schema.users_request import SalaryCreate, SalaryQuery, SalaryUpdate
from Dao.user_dao import get_employee, salary_entry, create_salary, combined_query, put_salary, del_salary_by_id, \
    summary_salary
from database import get_db
from api.response import ok, fail, server_error

user_router = APIRouter(tags=["薪资管理"])

@user_router.post("/salaries",
    summary="录入薪资",
    description="同一员工同一月份唯一；金额非负；不能录入未来年月；所属部门按写入时员工部门复制。")
def input_salaries(payload: SalaryCreate, db: Session = Depends(get_db)):
    emp = get_employee(payload.employee_id, db)
    if not emp:
        return fail(4004, "员工不存在")

    if payload.amount < 0:
        return fail(4222, "金额非法")

    try:
        input_datetime = datetime.strptime(payload.month, "%Y-%m").date()  # 只取年份和月份
    except ValueError:
        return fail(4222, "月份格式非法")
    today = datetime.now().date()
    if input_datetime > today:
        return fail(4222, "不能输入未来年月")
    if salary_entry(payload.employee_id, payload.month, db):
        return fail(4009, "该员工当月已录入")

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
        return server_error()

    return ok({
        "id": new_salary.id,
        "employee_id": new_salary.employee_id,
        "department_id": new_salary.department_id,
        "month": new_salary.month,
        "monthly_amount": new_salary.monthly_amount
    }, "录入成功")

@user_router.get("/salaries",
    summary="薪资查询",
    description="支持员工、部门、月份、金额区间与分页筛选，返回命中总数与金额合计。")
def get_salaries(query: SalaryQuery = Depends(), db: Session = Depends(get_db)):
    lst_data, total, total_amount = combined_query(query, db)
    if lst_data is None:
        return fail(4222, "区间非法（下限大于上限）")

    items = []
    for item in lst_data:
        items.append({
            "id": item.id,
            "employee_id": item.employee_id,
            "department_id": item.department_id,
            "month": item.month,
            "monthly_amount": item.monthly_amount
        })

    return ok({
        "page": query.page,
        "page_size": query.page_size,
        "total": total,
        "total_amount": total_amount,
        "items": items
    }, "查询成功")

@user_router.patch('/salaries/{id}',
    summary="更正薪资金额",
    description="仅允许更正金额，员工与月份一经写入不可修改。")
def change_salary(payload:SalaryUpdate, id:int = Path(...,description="薪资记录ID"), db: Session = Depends(get_db)):
    row = put_salary(id, payload.amount, db)
    if row is None:
        return fail(4004, "薪资记录不存在")
    return ok({
        "id": row.id,
        "employee_id": row.employee_id,
        "department_id": row.department_id,
        "month": row.month,
        "monthly_amount": row.monthly_amount
    }, "金额修改成功")

@user_router.delete('/salaries/{id}',
    summary="删除薪资记录",
    description="用于撤销误录，按记录ID删除单条记录。")
def delete_salary(id: int, db: Session = Depends(get_db)):
    rows = del_salary_by_id(id, db)
    if rows == 0:
        return fail(4004, "薪资记录不存在")
    return ok({"deleted": True}, "删除成功")

@user_router.get('/salaries/summary',
    summary="部门薪资汇总",
    description="按部门统计当月在职人数与薪资总额。")
def salary_summary(
    month: str | None = None,
    department_id: int = Query(..., description="部门ID"),
    db: Session = Depends(get_db)
):
    # 前端传了 month 才校验格式；没传就自动用当月
    if month is not None:
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            return fail(4222, "月份格式非法")

    data = summary_salary(db, month, department_id)
    return ok(data, "汇总成功")
