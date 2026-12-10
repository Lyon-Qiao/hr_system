from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException
from database import get_db
from model.departments import Departments
from schema.dept_request import DepartmentResponse, DepartmentNameResponse, DepartmentInfo, DepartmentsBase
from Dao import dept_dao

router = APIRouter(prefix="/api/v1", tags=["部门管理"])

@router.get("/departmens",response_model=DepartmentResponse)
def get_departments(db=Depends(get_db),
                    page:int=Query(1,ge=1),
                    page_size:int=Query(1,ge=1)):
    try:
        res,total=dept_dao.get_department(db,page,page_size)
        return {"items":res,"total":total}
    except:
        return {"massage":"无"}
@router.post("/departments",response_model=DepartmentNameResponse)
def post_departments(Dept:DepartmentsBase,db=Depends(get_db)):
    if not Dept.name:
        raise HTTPException(status_code=422, detail={"code":4222,"mgs":"部门名称不能为空"})
    if dept_dao.get_department_by_name(db,Dept.name):
        raise HTTPException(status_code=422,detail={"code":4222,"mgs":"部门已存在"})
    return dept_dao.create_department(db, Dept.name)

@router.get("/departments/{id:int}",response_model=DepartmentInfo)
def get_info(
        id:int,
        month:Optional[str]=Query(None,description='yyyy-MM,默认当月'),
        db=Depends(get_db)
):
    if not month:
        month = f"{datetime.now().year}-{datetime.now().month:02d}"
    res=dept_dao.get_department_info(db,id,month)
    if not res:
        raise HTTPException(status_code=422,detail={"code":4222,"mgs":"部门不存在"})
    return res

@router.patch("/departments/{id}",response_model=DepartmentNameResponse)
def update_departments(id:int,Dept:DepartmentsBase,db=Depends(get_db)):
    dept=dept_dao.get_department_by_id(db,id)
    if not dept:
        raise HTTPException(status_code=422,detail={"code":4004,"mgs":"部门不存在"})
    existing=db.query(Departments).filter(
    Departments.name == Dept.name,
    Departments.id != id
).first()
    if existing:
        raise HTTPException(status_code=422,detail={"code":4009,"mgs":"部门重复"})
    res = dept_dao.update_department(db, id, Dept.name)
    return res
@router.delete("/departments/{id}")
def delete_departments(id:int,db=Depends(get_db)):
    dept=dept_dao.get_department_by_id(db,id)
    if not dept:
        raise HTTPException(status_code=422, detail={"code":4004,"mgs":"部门不存在"})
    if dept_dao.check_department(db,id):
        raise HTTPException(status_code=422,detail={"code":4009,"mgs":"部门有在职员工"})
    dept_dao.delete_department(db,id)
    return {"message":"删除成功"}

