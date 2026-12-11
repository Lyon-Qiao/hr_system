from fastapi import APIRouter,Depends,Path,Query
from database import get_db, Session
from Dao import attendance_dao
from enums import AttendanceStatus
from schema.attendances import AttendanceUpdate,AttendanceCreate
from api.response import ok, fail, server_error
from typing import Optional
from datetime import datetime

attendances_router = APIRouter()

@attendances_router.get("/attendance-records/{id}",tags=["attendance-records"])
def check_attendances(id:int = Path(..., description="考勤记录详情"),db: Session = Depends(get_db)):
    try:
        result = attendance_dao.get_attendances_by_id(id,db)
    except Exception:
        return server_error()
    if not result:
        return fail(4004, "考勤记录不存在")
    return ok(result)

@attendances_router.delete("/attendance-records/{id}",tags=["attendance-records"])
def delete_attendances(id: int = Path(...,description="删除考勤记录"),db: Session = Depends(get_db)):
    try:
        result = attendance_dao.delete_attendances_by_id(id,db)
    except Exception:
        return server_error()
    if not result:
        return fail(4004, "考勤记录不存在")
    return ok({"deleted": True}, "删除成功")

@attendances_router.patch("/attendance-records/{id}",tags=["attendance-records"])
def change_attendances(id:int,update_data:AttendanceUpdate,db: Session = Depends(get_db)):
    try:
        record = attendance_dao.change_attendances_by_id(id,update_data.model_dump(),db)
    except Exception:
        return server_error()
    if not record:
        return fail(4004, "考勤记录不存在")
    return ok(record, "更正成功")

@attendances_router.get("/attendance-records",tags=["attendance-records"])
def get_attendance_records(
        employee_id: Optional[int] = Query(None, description='员工编号'),
        department_id:Optional[int] = Query(None, description='部门编号'),
        date_from: Optional[datetime] = Query(None,description='起始日期'),
        date_to: Optional[datetime] = Query(None,description='结束日期'),
        status: Optional[AttendanceStatus] = Query(None, description='考勤状态'),
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(10, ge=1, le=100, description="每页数量"),
        db: Session = Depends(get_db)
):
    if date_from and date_to and date_from > date_to:
        return fail(4222, '日期区间颠倒：开始日期不能晚于结束日期')
    try:
        result = attendance_dao.get_attendance_list(db=db,
            employee_id=employee_id,
            department_id=department_id,
            date_from=date_from,
            date_to=date_to,
            status=status,
            page=page,
            page_size=page_size)
    except Exception:
        return server_error()
    return ok(result)

@attendances_router.post("/attendance-records",summary="录入考勤",tags=["attendance-records"])
def create_attendance(data: AttendanceCreate, db: Session = Depends(get_db)):
    try:
        code, message, record_data = attendance_dao.create_attendance_record(data, db)
    except Exception:
        return server_error()
    if code == 2000:
        return ok(record_data, message)
    return fail(code, message)
