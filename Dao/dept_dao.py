
from fastapi import HTTPException
from sqlalchemy.orm import Session
from model.departments import Departments
from model.employees import Employees
from model.salaries import Salaries
from model.attendances import AttendanceRecords
from sqlalchemy import func


def get_department(db: Session,page:int=1,page_size:int=10):
    """"""
    data=(db.query(Departments.id,
                  Departments.name,
                  func.count(Employees.id).label('headcount'))
                .outerjoin(Employees,
                           (Employees.dept_id==Departments.id) &
                           (Employees.achieve=='未归档'))
                .group_by(Departments.id, Departments.name))
    total=data.count()
    res=data.offset((page-1)*page_size).limit(page_size).all()
    return res,total
def get_department_by_name(db: Session, name: str):
    """检查部门名称是否已存在"""
    return db.query(Departments).filter(Departments.name == name).first()
def create_department(db: Session, name: str):

    if not name:
        raise HTTPException(status_code=4222, detail="部门名称不能为空")
    exists = get_department_by_name(db, name)
    if exists:
        raise HTTPException(status_code=4009,detail="部门已存在")
    new_dept = Departments(name=name)
    db.add(new_dept)
    db.commit()
    db.refresh(new_dept)
    return new_dept

def get_department_info(db: Session,department_id:int,month:str):
    dept = db.query(Departments).filter(Departments.id == department_id).first()
    if not dept:
        return None
    headcount=db.query(Employees).filter(
        Employees.dept_id == department_id,Employees.achieve=='未归档').count()

    salary_total=db.query(func.sum(Salaries.monthly_amount)).filter(
        Salaries.department_id==department_id,
        Salaries.month==month
    ).scalar() or 0

    unnormal_count = db.query(
        func.count(func.distinct(AttendanceRecords.employee_id))
    ).filter(
        AttendanceRecords.department_id == department_id,
        AttendanceRecords.date.like(f"{month}%"),
        AttendanceRecords.status.in_(["迟到","缺勤"]),
        AttendanceRecords.deleted == False
    ).scalar() or 0

    return {
        'id': dept.id,
        'name': dept.name,
        'headcount': headcount,
        'salary_total': int(salary_total or 0),
        'anomaly_employees': unnormal_count}


def get_department_by_id(db: Session, department_id: int):
    """id获取部门信息"""
    return db.query(Departments).filter(Departments.id == department_id).first()

def update_department(db: Session, dept_id: int, name: str):
    """更新部门名称"""
    dept=db.query(Departments).filter(Departments.id == dept_id).first()
    if dept:
        dept.name = name
        db.commit()
        db.refresh(dept)
    return dept

def check_department(db: Session,dept_id:int):
    """检查删除部门是否还有员工"""
    dept=db.query(Employees).filter(
        Employees.dept_id == dept_id,Employees.achieve.in_(['已归档','未归档'])).first()
    return dept
def delete_department(db: Session,dept_id:int):
    """删除部门"""
    dept=db.query(Departments).filter(Departments.id == dept_id).first()
    if not dept:
        return False
    try:
        db.delete(dept)
        db.commit()
        return True
    except Exception:
        db.rollback()
