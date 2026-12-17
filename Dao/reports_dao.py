from database import Session
from model.employees import Employees
from model.departments import Departments
from model.salaries import Salaries
from model.attendances import AttendanceRecords
from sqlalchemy import func,distinct


def get_overview_data(month:str,db:Session):
        # 统计在职人数
        headcount = db.query(func.count(Employees.id)).filter(Employees.achieve=='未归档').scalar()
        # 部门数
        department_count = db.query(func.count(Departments.id)).scalar()
        # 当月薪资总额
        salary_total = db.query(func.sum(Salaries.monthly_amount)).filter(Salaries.month == month).scalar()
        if salary_total is None:
                salary_total = 0.0
        # 异常人数
        anomaly_count = db.query(func.count(distinct(AttendanceRecords.employee_id))).filter(
                func.DATE_FORMAT(AttendanceRecords.date, '%Y-%m') == month,
                AttendanceRecords.status.in_(['迟到', '缺勤']),
                AttendanceRecords.deleted == False
        ).scalar()

        return {
                "headcount": headcount,
                "department_count": department_count,
                "salary_total": float(salary_total),
                "anomaly_employees": anomaly_count
        }

def get_department_headcount_data(db: Session):
    # 核心查询：查部门ID、部门名、数员工人数
    results = db.query(
        Departments.id.label("department_id"),
        Departments.name.label("name"),
        func.count(Employees.id).label("headcount")
    ).join(
        Employees, Departments.id == Employees.dept_id  # 注意这里用 Employees 里的 dept_id
    ).filter(
        Employees.achieve == '未归档'  # 只要在职的
    ).group_by(
        Departments.id, Departments.name  # 按部门分组
    ).order_by(
        func.count(Employees.id).desc()  # 按人数倒序
    ).all()

    # 组装成前端需要的列表格式
    items = []
    for row in results:
        items.append({
            "department_id": row.department_id,
            "name": row.name,
            "headcount": row.headcount
        })

    return {"items": items}


from sqlalchemy import func
from model.employees import Employees
from model.departments import Departments
from model.salaries import Salaries


def get_salary_by_department_data(month: str, db: Session):
    # 1. 核心聚合查询：按部门分组，求薪资总额，求去重员工数
    results = db.query(
        Departments.id.label("department_id"),
        Departments.name.label("name"),
        func.sum(Salaries.monthly_amount).label("total_amount"),
        func.count(func.distinct(Salaries.employee_id)).label("headcount")
    ).join(
        # 关联1：部门表 连 薪资表 (通过薪资表的 department_id)
        Salaries, Departments.id == Salaries.department_id
    ).filter(
        Salaries.month == month
    ).group_by(
        Departments.id, Departments.name
    ).all()

    # 2. 组装数据并计算人均薪资
    items = []
    for row in results:
        total_amount = float(row.total_amount or 0)  # 处理 None 情况
        headcount = row.headcount or 0

        # 计算人均（防止除数为0）
        avg_amount = total_amount / headcount if headcount > 0 else 0.0

        items.append({
            "department_id": row.department_id,
            "name": row.name,
            "total_amount": total_amount,
            "avg_amount": round(avg_amount, 2),  # 保留两位小数
            "headcount": headcount
        })

    # 可选：按 total_amount 倒序排列（通常成本看板需要把花钱最多的部门放前面）
    items.sort(key=lambda x: x["total_amount"], reverse=True)

    return items


from sqlalchemy import func, distinct
from model.attendances import AttendanceRecords


def get_attendance_anomalies_data(department_id: int, month: str, page: int, page_size: int, db: Session):
    # 1. 构建基础查询条件（部门 + 月份 + 异常状态）
    query = db.query(AttendanceRecords).filter(
        AttendanceRecords.department_id == department_id,
        func.DATE_FORMAT(AttendanceRecords.date, '%Y-%m') == month,
        AttendanceRecords.status.in_(['迟到', '缺勤']),
        AttendanceRecords.deleted == False
    )

    # 2. 计算全局统计数（在分页前统计）
    # record_count: 异常记录总数（不去重）
    record_count = query.count()
    # employee_count: 异常去重人数（去重）
    employee_count = db.query(func.count(distinct(AttendanceRecords.employee_id))).filter(
        AttendanceRecords.department_id == department_id,
        func.DATE_FORMAT(AttendanceRecords.date, '%Y-%m') == month,
        AttendanceRecords.status.in_(['迟到', '缺勤']),
        AttendanceRecords.deleted == False
    ).scalar() or 0

    # 3. 分页查询明细，按日期倒序
    offset = (page - 1) * page_size
    items = query.order_by(AttendanceRecords.date.desc()).offset(offset).limit(page_size).all()

    return {
        "items": items,
        "record_count": record_count,
        "employee_count": employee_count,
        "total": record_count  # 一般分页的 total 就是总记录数
    }


def get_attendance_monthly_data(department_id: int, month: str, db: Session):
    # 1. 基础过滤条件
    filters = [
        AttendanceRecords.department_id == department_id,
        func.DATE_FORMAT(AttendanceRecords.date, '%Y-%m') == month,
        AttendanceRecords.deleted == False
    ]

    # 2. 查询总记录数
    total_records = db.query(func.count(AttendanceRecords.id)).filter(*filters).scalar() or 0

    # 3. 按状态分组统计
    # 我们可以利用 SQL 的条件聚合，也可以直接查出来在 Python 里算，这里用条件聚合更优雅
    # 如果是 MySQL，可以这么写
    stats = db.query(
        func.sum(func.if_(AttendanceRecords.status == '正常', 1, 0)).label('normal'),
        func.sum(func.if_(AttendanceRecords.status == '迟到', 1, 0)).label('late'),
        func.sum(func.if_(AttendanceRecords.status == '缺勤', 1, 0)).label('absent')
    ).filter(*filters).first()

    normal = int(stats.normal or 0)
    late = int(stats.late or 0)
    absent = int(stats.absent or 0)

    # 4. 计算异常数与异常率
    anomaly_count = late + absent
    # 异常率：异常记录数 / 总记录数 (防止除数为 0)
    anomaly_rate = round((anomaly_count / total_records), 4) if total_records > 0 else 0.0

    return {
        "total_records": total_records,
        "normal": normal,
        "late": late,
        "absent": absent,
        "anomaly_count": anomaly_count,
        "anomaly_rate": anomaly_rate
    }
