from fastapi import HTTPException
from sqlalchemy.orm import Session
from model import salaries,employees
from sqlalchemy import func
from datetime import datetime

from schema.users_request import SalaryQuery


def get_employee(emp_id: int, db: Session):#通过id找到员工
    return db.query(employees.Employees).filter(employees.Employees.id == emp_id).first()

def salary_entry(emp_id: int, month: str, db: Session):#查看薪水是否被录入
    return db.query(salaries.Salaries).filter(
        salaries.Salaries.employee_id == emp_id,
        salaries.Salaries.month == month
    ).first()

def create_salary(emp_id: int, dept_id: int, month: str, amount: int, db: Session):
    obj = salaries.Salaries(
        employee_id=emp_id,
        department_id=dept_id,
        month=month,
        monthly_amount=amount
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def combined_query(query: SalaryQuery, db: Session):
    # 区间校验放最前面
    if query.min_amount is not None and query.max_amount is not None:
        if query.max_amount < query.min_amount:
            return None, 0, 0

    # 统计查询：只算总数、总金额，不加 offset / limit
    q_stat = db.query(
        func.count(salaries.Salaries.id).label("cnt"),
        func.sum(salaries.Salaries.monthly_amount).label("sum_amt")
    )#聚合
    q_detail = db.query(salaries.Salaries)#明细
    if query.min_amount is not None:
        q_stat = q_stat.filter(salaries.Salaries.monthly_amount >= query.min_amount)
        q_detail = q_detail.filter(salaries.Salaries.monthly_amount >= query.min_amount)
    if query.max_amount is not None:
        q_stat = q_stat.filter(salaries.Salaries.monthly_amount <= query.max_amount)
        q_detail = q_detail.filter(salaries.Salaries.monthly_amount <= query.max_amount)
    if query.employee_id is not None:
        q_stat = q_stat.filter(salaries.Salaries.employee_id == query.employee_id)
        q_detail = q_detail.filter(salaries.Salaries.employee_id == query.employee_id)
    if query.department_id is not None:
        q_stat = q_stat.filter(salaries.Salaries.department_id == query.department_id)
        q_detail = q_detail.filter(salaries.Salaries.department_id == query.department_id)
    if query.month is not None:
        q_stat = q_stat.filter(salaries.Salaries.month == query.month)
        q_detail = q_detail.filter(salaries.Salaries.month == query.month)

    stat = q_stat.first()
    if stat is None:
        total = 0
        total_amount = 0
    else:
        total = stat.cnt
        total_amount = stat.sum_amt or 0

    offset = (query.page - 1) * query.page_size
    q_detail = q_detail.offset(offset).limit(query.page_size)
    list_data = q_detail.all()

    return list_data, total, total_amount

def put_salary(salary_id: int, amount: int, db: Session):
    row = db.query(salaries.Salaries).filter(salaries.Salaries.id == salary_id).first()
    if row is None:
        return None
    row.monthly_amount = amount
    db.commit()
    db.refresh(row)  # 刷新，拿到最新数据
    return row

# Dao/user_dao.py 新增
def del_salary_by_id(salary_id: int, db: Session):
    row = db.query(salaries.Salaries).filter(salaries.Salaries.id == salary_id).first()
    if row is None:
        return 0
    db.delete(row)
    db.commit()
    return 1

# def del_salary(query: SalaryQuery, db: Session):
#     if query.min_amount is not None and query.max_amount is not None:
#         if query.max_amount < query.min_amount:
#             return None
#     q = db.query(salaries.Salaries)
#     if query.min_amount is not None:
#         q = q.filter(salaries.Salaries.monthly_amount >= query.min_amount)
#     if query.max_amount is not None:
#         q = q.filter(salaries.Salaries.monthly_amount <= query.max_amount)
#     if query.employee_id is not None:
#         q= q.filter(salaries.Salaries.employee_id == query.employee_id)
#     if query.department_id is not None:
#         q = q.filter(salaries.Salaries.department_id == query.department_id)
#     if query.month is not None:
#         q = q.filter(salaries.Salaries.month == query.month)
#
#     rows = q.delete()
#     db.commit()
#     return rows

def summary_salary(db: Session,month:str | None = None,department_id:int | None = None):
    if month is None:
        month = datetime.now().strftime("%Y-%m")
    q = db.query(
        salaries.Salaries.department_id,
        func.count(salaries.Salaries.id).label("总人数"),
        func.sum(salaries.Salaries.monthly_amount).label("总薪资")
    ).filter(salaries.Salaries.month == month)
    if department_id is not None:
        q = q.filter(salaries.Salaries.department_id == department_id)
    q.group_by(salaries.Salaries.department_id)
    res = q.all()
    out = []
    for i in res:
        out.append({
            "department_id": i.department_id,
            "person_count": i.总人数,
            "total_money": i.总薪资 or 0
        })
    return out


