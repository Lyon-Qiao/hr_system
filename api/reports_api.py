from fastapi import APIRouter,Depends,Query
from database import get_db, Session
from Dao import reports_dao
from api.response import ok, fail, server_error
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
            return fail(4222, "月份格式错误")

    try:
        result = reports_dao.get_overview_data(month,db)
    except Exception:
        return server_error()
    return ok(result)


@report_router.get("/reports/department-headcount", tags=["reports"], summary="部门人数分布")
def get_department_headcount(
    month: str = Query(None, description="月份(可选，当前逻辑不影响结果)"),
    db: Session = Depends(get_db)
):
    try:
        result = reports_dao.get_department_headcount_data(db)
    except Exception:
        return server_error()
    return ok(result)


@report_router.get("/reports/salary-by-department", tags=["reports"], summary="部门人力成本对比")
def get_salary_by_department(
    month: str = Query(None, description="月份，如 2023-10，默认当月"),
    db: Session = Depends(get_db)
):
    if not month:
        month = datetime.now().strftime("%Y-%m")
    else:
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            return fail(4222, "月份格式错误")

    try:
        items = reports_dao.get_salary_by_department_data(month, db)
    except Exception:
        return server_error()
    return ok({"items": items})


@report_router.get("/reports/attendance-anomalies", tags=["reports"], summary="考勤异常报表")
def get_attendance_anomalies(
        department_id: int = Query(..., description="部门ID（必填）"),
        month: str = Query(..., description="月份，如 2023-10（必填）"),
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(10, ge=1, le=100, description="每页数量"),
        db: Session = Depends(get_db)
):
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        return fail(4222, "月份格式错误")

    try:
        result = reports_dao.get_attendance_anomalies_data(department_id, month, page, page_size, db)
    except Exception:
        return server_error()
    return ok(result)


@report_router.get("/reports/attendance-monthly", tags=["reports"], summary="考勤月度汇总")
def get_attendance_monthly(
        department_id: int = Query(..., description="部门ID（必填）"),
        month: str = Query(..., description="月份，如 2023-10（必填）"),
        db: Session = Depends(get_db)
):
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        return fail(4222, "月份格式错误")

    try:
        result = reports_dao.get_attendance_monthly_data(department_id, month, db)
    except Exception:
        return server_error()
    return ok(result)
