from fastapi import APIRouter,Depends,Path,HTTPException,Query
from database import get_db, Session
from Dao import attendance_dao,reports_dao
from enums import AttendanceStatus
from schema.attendances import AttendanceUpdate,AttendanceCreate
from typing import Optional
from datetime import datetime


report_router = APIRouter()

@report_router.get("/reports/overview",tags=["reports"])
def get_overview(
        month:str = Query(default=None,description="月份，格式如 2023-10，默认当月"),
        db: Session = Depends(get_db)):
    if not month:
        month = datetime.today().strftime("%Y-%m")
    else:
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            return {"status_code":4222,"message":"月份格式错误"}

    try:
        result = reports_dao.get_overview_data(month,db)
        return {"status_code":2000,"result":result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@report_router.get("/reports/department-headcount", tags=["reports"], summary="部门人数分布")
def get_department_headcount(
    month: str = Query(None, description="月份(可选，当前逻辑不影响结果)"),
    db: Session = Depends(get_db)
):
    try:
        result = reports_dao.get_department_headcount_data(db)
        return {'status_code': 2000, 'result': result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@report_router.get("/reports/salary-by-department", tags=["reports"], summary="部门人力成本对比")
def get_salary_by_department(
    month: str = Query(None, description="月份，如 2023-10，默认当月"),
    db: Session = Depends(get_db)
):
    # 1. 处理默认月份和格式校验
    if not month:
        month = datetime.now().strftime("%Y-%m")
    else:
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            return {"status_code":4222,"message":"月份格式错误"}

    try:
        # 2. 调用 DAO
        items = reports_dao.get_salary_by_department_data(month, db)
        return {'status_code': 2000, 'result': {'items': items}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@report_router.get("/reports/attendance-anomalies", tags=["reports"], summary="考勤异常报表")
def get_attendance_anomalies(
        department_id: int = Query(..., description="部门ID（必填）"),
        month: str = Query(..., description="月份，如 2023-10（必填）"),
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(10, ge=1, le=100, description="每页数量"),
        db: Session = Depends(get_db)
):
    # 校验月份
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        return {"status_code":4222,"message":"月份格式错误"}

    try:
        result = reports_dao.get_attendance_anomalies_data(department_id, month, page, page_size, db)
        return {'status_code': 2000, 'result': result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@report_router.get("/reports/attendance-monthly", tags=["reports"], summary="考勤月度汇总")
def get_attendance_monthly(
        department_id: int = Query(..., description="部门ID（必填）"),
        month: str = Query(..., description="月份，如 2023-10（必填）"),
        db: Session = Depends(get_db)
):
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        return {"status_code":4222,"message":"月份格式错误"}

    try:
        result = reports_dao.get_attendance_monthly_data(department_id, month, db)
        return {'status_code': 2000, 'result': result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
