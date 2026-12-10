from model import Employees, Salaries,Departments,Roles
from schema.employee_management import EmployeeCreate, EmployeeUpdate,EmployeesQuery

def employee_fields(employee: Employees) -> dict:
    return {
        "id": employee.id,
        "employee_no": employee.employee_no,
        "name": employee.name,
        "position": employee.position,
        "department_id": employee.dept_id,
        "department": employee.department.name,
        "role_id": employee.role_id,
        "role": employee.role.name,
        "achieve": employee.achieve,
    }

def get_employee_info(db, employee_id:int):
    employee = db.query(Employees).filter(Employees.id == employee_id).first()
    if employee is None:
        return None

    salary = db.query(Salaries).filter(Salaries.employee_id == employee_id).order_by(Salaries.month.desc()).first()

    latest_salary_month = None
    if salary is not None:
        latest_salary_month = salary.month

    return {**employee_fields(employee), "latest_salary_month": latest_salary_month}

def create_employee(db, data: EmployeeCreate):
    dept_no = db.query(Employees).filter(Employees.employee_no == data.employee_no).first()
    if dept_no is not None:
        return 4009,'该工号已存在',None

    department = db.query(Departments).filter(Departments.id == data.department_id).first()
    if department is None:
        return 4222,'部门不存在',None

    role = db.query(Roles).filter(Roles.id == data.role_id).first()
    if role is None:
        return 4222,'角色不存在',None

    employee = Employees(
        employee_no=data.employee_no,
        name=data.name,
        position=data.position,
        dept_id=data.department_id,
        role_id=data.role_id,
        achieve="未归档"
    )
    db.add(employee)
    db.commit()

    return 2000, "创建成功", {**employee_fields(employee), "latest_salary_month": None}

def update_employee(db, employee_id: int, changes: dict):
    employee = db.query(Employees).filter(Employees.id == employee_id).first()
    if employee is None:
        return 4004, "员工不存在", None

    if "department_id" in changes:
        department = db.query(Departments).filter(Departments.id == changes["department_id"]).first()
        if department is None:
            return 4222, "部门不存在", None

    if "role_id" in changes:
        role = db.query(Roles).filter(Roles.id == changes["role_id"]).first()
        if role is None:
            return 4222, "角色不存在", None

    # 只更新字典里有的字段。
    if "name" in changes:
        employee.name = changes["name"]

    if "position" in changes:
        employee.position = changes["position"]

    if "department_id" in changes:
        employee.dept_id = changes["department_id"]

    if "role_id" in changes:
        employee.role_id = changes["role_id"]

    if "archived" in changes:
        if changes["archived"]:
            employee.achieve = "已归档"
        else:
            employee.achieve = "未归档"

    db.commit()

    # 返回提交后的员工档案。
    return 2000, "更新成功", employee_fields(employee)

def delete_employee(db, employee_id: int):
    employee = db.query(Employees).filter(Employees.id == employee_id).first()
    if employee is None:
        return 4004,'员工不存在',None

    if employee.achieve != '已归档':
        employee.achieve = '已归档'
        db.commit()

    result = {"archived": True, "id": employee_id}
    return 2000,'员工已归档',result

def query_employees(db,filters:EmployeesQuery):
    query = db.query(Employees).filter(Employees.achieve == filters.archive)
    if filters.employee_no is not None:
        query = query.filter(Employees.employee_no == filters.employee_no)
    if filters.name is not None:
        query = query.filter(Employees.name.like(f"%{filters.name}%"))
    if filters.department_id is not None:
        query = query.filter(Employees.dept_id == filters.department_id)
    total = query.count()
    offset = (filters.page - 1) * filters.page_size
    employees = query.order_by(Employees.id).offset(offset) .limit(filters.page_size).all()
    items = [employee_fields(employee) for employee in employees]
    return {
        "items": items,
        "total": total,
        "page": filters.page,
        "page_size": filters.page_size,
    }