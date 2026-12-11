from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from database import get_db
from model.departments import Departments
from schema.dept_request import DepartmentResponse, DepartmentNameResponse, DepartmentInfo, DepartmentsBase
from Dao import dept_dao
from api.response import ok, fail, server_error

router = APIRouter(tags=["部门管理"])

@router.get("/departments",response_model=DepartmentResponse)
def get_departments(db=Depends(get_db),
                    page:int=Query(1,ge=1),
                    page_size:int=Query(20,ge=1,le=100)):
    try:
        res,total=dept_dao.get_department(db,page,page_size)
    except Exception:
        return server_error()
    return ok({"items":res,"total":total})

@router.post("/departments",response_model=DepartmentNameResponse)
def post_departments(Dept:DepartmentsBase,db=Depends(get_db)):
    if not Dept.name:
        return fail(4222, "部门名称不能为空")
    if dept_dao.get_department_by_name(db,Dept.name):
        return fail(4009, "部门已存在")
    try:
        dept = dept_dao.create_department(db, Dept.name)
    except Exception:
        db.rollback()
        return server_error()
    return ok({"id": dept.id, "name": dept.name}, "创建成功")

@router.get("/departments/{id}",response_model=DepartmentInfo)
def get_info(
        id:int,
        month:Optional[str]=Query(None,description='yyyy-MM,默认当月'),
        db=Depends(get_db)
):
    if not month:
        month = f"{datetime.now().year}-{datetime.now().month:02d}"
    else:
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            return fail(4222, "月份格式错误")
    try:
        res=dept_dao.get_department_info(db,id,month)
    except Exception:
        return server_error()
    if not res:
        return fail(4004, "部门不存在")
    return ok(res)

@router.patch("/departments/{id}",response_model=DepartmentNameResponse)
def update_departments(id:int,Dept:DepartmentsBase,db=Depends(get_db)):
    dept=dept_dao.get_department_by_id(db,id)
    if not dept:
        return fail(4004, "部门不存在")
    existing=db.query(Departments).filter(
    Departments.name == Dept.name,
    Departments.id != id
).first()
    if existing:
        return fail(4009, "部门重复")
    dept = dept_dao.update_department(db, id, Dept.name)
    return ok({"id": dept.id, "name": dept.name}, "修改成功")

@router.delete("/departments/{id}")
def delete_departments(id:int,db=Depends(get_db)):
    dept=dept_dao.get_department_by_id(db,id)
    if not dept:
        return fail(4004, "部门不存在")
    if dept_dao.check_department(db,id):
        return fail(4009, "部门有在职员工")
    try:
        dept_dao.delete_department(db,id)
    except Exception:
        db.rollback()
        return server_error()
    return ok({"deleted": True}, "删除成功")
