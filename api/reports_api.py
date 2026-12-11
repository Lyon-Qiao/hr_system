from fastapi import APIRouter,Depends,Query
from database import get_db, Session
from Dao import reports_dao
from api.response import ok, fail, server_error
from datetime import datetime


report_router = APIRouter(tags=["报表与看板"])

@report_router.get("/reports/overview",
    summary="人事概览",
    description="员工总数、部门数量、当月薪资总额与考勤异常人数。")
def get_overview(
        month:str = Query(default=None,description="月份，格式 yyyy-MM，默认当月"),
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


@report_router.get("/reports/department-headcount",
    summary="部门人数分布",
    description="按部门统计在职人数，用于查看组织人力分布。")
def get_department_headcount(
    month: str = Query(None, description="月份，可选，当前不影响结果"),
    db: Session = Depends(get_db)
):
    try:
        result = reports_dao.get_department_headcount_data(db)
    except Exception:
        return server_error()
    return ok(result)


@report_router.get("/reports/salary-by-department",
    summary="部门人力成本",
    description="按部门统计当月薪资总额、人均薪资与人数。")
def get_salary_by_department(
    month: str = Query(None, description="月份，格式 yyyy-MM，默认当月"),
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


@report_router.get("/reports/attendance-anomalies",
    summary="考勤异常报表",
    description="按部门与月份返回异常明细，同时给出异常记录数与去重异常人数。")
def get_attendance_anomalies(
        department_id: int = Query(..., description="部门ID"),
        month: str = Query(..., description="月份，格式 yyyy-MM"),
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


@report_router.get("/reports/attendance-monthly",
    summary="考勤月度汇总",
    description="返回各状态计数、异常记录数与异常率，用于部门月度汇报。")
def get_attendance_monthly(
        department_id: int = Query(..., description="部门ID"),
        month: str = Query(..., description="月份，格式 yyyy-MM"),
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
