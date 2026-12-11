from fastapi import APIRouter,Query
import database
from Dao.employee_management import get_employee_info,create_employee,update_employee,delete_employee,query_employees
from schema.employee_management import EmployeeCreate, EmployeeUpdate,EmployeesQuery
from api.response import ok, fail, server_error

employee_management_router = APIRouter(tags=['employee_management'])


@employee_management_router.get("/employees/{id}", summary="查询员工详情")
def get_employee_detail(id: int):
    db = database.Session()
    try:
        employee_detail = get_employee_info(db, id)
    except Exception:
        db.rollback()
        return server_error()
    finally:
        db.close()

    if employee_detail is None:
        return fail(4004, "员工不存在")
    return ok(employee_detail)

@employee_management_router.post('/employees',summary='新建员工档案')
def add_employee(data:EmployeeCreate):
    db = database.Session()
    try:
        code,message,result = create_employee(db, data)
    except Exception:
        db.rollback()
        return server_error()
    finally:
        db.close()

    if code == 2000:
        return ok(result, message)
    return fail(code, message)

@employee_management_router.patch("/employees/{id}", summary="更新员工档案")
def patch_employee(id: int, data: EmployeeUpdate | None = None):
    changes = {}
    if data is not None:
        changes = data.model_dump(exclude_unset=True)
    if not changes:
        return fail(4222, "请至少提供一个要更新的字段")

    db = database.Session()
    try:
        code, message, result = update_employee(db, id, changes)
    except Exception:
        db.rollback()
        return server_error()
    finally:
        db.close()

    if code == 2000:
        return ok(result, message)
    return fail(code, message)

@employee_management_router.delete('/employees/{id}',summary='修改员工在职状态')
def achieve_employee(id: int):
    db = database.Session()
    try:
        code, message, result = delete_employee(db, id)
    except Exception:
        db.rollback()
        return server_error()
    finally:
        db.close()

    if code == 2000:
        return ok(result, message)
    return fail(code, message)

@employee_management_router.get('/employees',summary='查询员工列表')
def search_employees(employee_no: str | None = Query(default=None),
    name: str | None = Query(default=None),
    department_id: str | None = Query(default=None),
    archive: str = Query(default="未归档"),
    page: str = Query(default="1"),
    page_size: str = Query(default="20")):
    db = database.Session()
    try:
        filters = EmployeesQuery(
            employee_no=employee_no,
            name=name,
            department_id=department_id,
            archive=archive,
            page=int(page),
            page_size=int(page_size),
        )
        result = query_employees(db, filters)
    except ValueError:
        return fail(4222, "分页参数非法")
    except Exception:
        db.rollback()
        return server_error()
    finally:
        db.close()
    return ok(result)
