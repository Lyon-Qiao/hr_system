from fastapi import APIRouter,Depends,Path,HTTPException,Query
from database import get_db, Session
from Dao import attendance_dao
from enums import AttendanceStatus
from schema.attendances import AttendanceUpdate,AttendanceCreate
from typing import Optional
from datetime import datetime
attendances_router = APIRouter()

@attendances_router.get("/attendance-records/{id}",tags=["attendance-records"])
def check_attendances(id:int = Path(..., description="考勤记录详情"),db: Session = Depends(get_db)):
    try:
        result = attendance_dao.get_attendances_by_id(id,db)
        if not result:
            return {'status_code': 4004, 'message': '考勤记录不存在'}
        return {'status_code': 2000,'result': result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@attendances_router.delete("/attendance-records/{id}",tags=["attendance-records"])
def delete_attendances(id: int = Path(...,description="删除考勤记录"),db: Session = Depends(get_db)):
    try:
        result = attendance_dao.delete_attendances_by_id(id,db)
        if not result:
            return {'status_code': 4004, 'message': '考勤记录不存在'}
        return {'status_code': 2000,'result': "删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@attendances_router.patch("/attendance-records/{id}",tags=["attendance-records"])
# AttendanceUpdate是从schme里面校验,也就是enums里面限定的值给到update_data
def change_attendances(id:int,update_data:AttendanceUpdate,db: Session = Depends(get_db)):
    try:
        # 把传进来的数据改成dict去修改
        update_dict = update_data.model_dump()
        result = attendance_dao.change_attendances_by_id(id,update_dict,db)
        if not result:
            return {'status_code': 4004,"message":"修改失败"}
        return {'status_code': 2000,'result': "修改成功"}

    except Exception as e:
        return {'status_code': 4222, 'message': f"状态非法: {str(e)}"}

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
    if date_from and date_to:
        if date_from > date_to:
            return {'status_code': 4222, 'message': '日期区间颠倒：开始日期不能晚于结束日期'}
    try:
        result = attendance_dao.get_attendance_list(db=db,
            employee_id=employee_id,
            department_id=department_id,
            date_from=date_from,
            date_to=date_to,
            status=status,
            page=page,
            page_size=page_size)
        # if not result:
        #     return {'status_code': 4004, 'message': '考勤记录不存在'}
        return {'status_code': 2000,'result': result}
    except Exception as e:
        return {'status_code': 500, 'message': f"服务器内部错误: {str(e)}"}

@attendances_router.post("/attendance-records",summary="录入考勤",tags=["attendance-records"])
def create_attendance(data: AttendanceCreate, db: Session = Depends(get_db)):
    try:
        code, message, record_data = attendance_dao.create_attendance_record(data, db)

        if code == 2000:
            return {'status_code': 2000, 'message': message, 'result': record_data}
        if code == 4004:
            return {'status_code': 4004, 'message': message}
        if code == 4009:
            return {'status_code': 4009, 'message': message}
        return

    except Exception as e:
        return {'status_code': 4222, 'message': f"日期或状态非法: {str(e)}"}


