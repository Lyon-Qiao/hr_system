from model.attendances import AttendanceRecords
from sqlalchemy.orm import Session
from datetime import datetime,time
from enums import AttendanceStatus
from scheme.attendances import AttendanceCreate
from model.employees import Employees

def get_attendances_by_id(check_id:int,db:Session):
    # 根据id查询数据库中的用户的信息
    return db.query(AttendanceRecords).filter(AttendanceRecords.id == check_id).first()

def delete_attendances_by_id(check_id:int,db:Session):
    user = db.query(AttendanceRecords).filter(AttendanceRecords.id == check_id).first()
    if user:
        db.delete(user)
        db.commit()
        return True
    return False

def change_attendances_by_id(check_id:int,update_data:dict,db:Session):
    record = db.query(AttendanceRecords).filter(AttendanceRecords.id == check_id).first()
    if record:
        if 'status' in update_data:
            print(update_data)
            record.status = update_data["status"]
        db.commit()
        db.refresh(record)
        return True
    return False

def get_attendance_list(
    db: Session,
    employee_id: int = None,
    department_id: int = None,
    date_from: datetime = None,
    date_to: datetime = None,
    status: AttendanceStatus = None,
    page: int = 1,
    page_size: int = 10
):
    # 这个就是sql查询语句
    query = db.query(AttendanceRecords)

    # 2. 动态拼接查询条件 (如果前端传了值，才拼接 WHERE 语句),连续filter过滤
    if employee_id:
        query = query.filter(AttendanceRecords.employee_id == employee_id)
    if department_id:
        query = query.filter(AttendanceRecords.department_id == department_id)
    if status:
        query = query.filter(AttendanceRecords.status == status)

    # 日期区间查询
    if date_from:
        # 大于等于开始日期
        query = query.filter(AttendanceRecords.date >= date_from)
    if date_to:
        # 小于等于结束日期
        query = query.filter(AttendanceRecords.date <= date_to)

    # 3. 获取总条数 (在分页之前获取，用于前端显示总页数)
    total = query.count()

    # 4. 分页查询
    # 计算偏移量：(当前页 - 1) * 每页数量
    offset = (page - 1) * page_size
    # 按日期倒序排列，最新的在前面
    items = query.order_by(AttendanceRecords.date.desc()).offset(offset).limit(page_size).all()

    # 5. 返回前端需要的格式
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }

def create_attendance_record(data:AttendanceCreate, db:Session):
    employee = db.query(Employees).filter(Employees.id == data.employee_id).first()
    if not employee:
        return 4004, "员工不存在", None
    start_of_day = datetime.combine(data.date.date(), time.min)
    end_of_day = datetime.combine(data.date.date(), time.max)

    existing_record = db.query(AttendanceRecords).filter(
        AttendanceRecords.employee_id == data.employee_id,
        AttendanceRecords.date >= start_of_day,
        AttendanceRecords.date <= end_of_day
    ).first()

    if existing_record:
        return 4009, "该员工当日已有记录", None

    new_record = AttendanceRecords(
        employee_id=data.employee_id,
        department_id=employee.dept_id,  # 【关键】复制员工部门
        date=data.date,
        status=data.status
    )

    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return 2000, "录入成功", new_record

