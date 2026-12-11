from fastapi import APIRouter,Path,Query
import database
from Dao.employee_management import get_employee_info,create_employee,update_employee,delete_employee,query_employees
from schema.employee_management import EmployeeCreate, EmployeeUpdate,EmployeesQuery
from api.response import ok, fail, server_error

employee_management_router = APIRouter(tags=['员工管理'])


@employee_management_router.get("/employees/{id}",
    summary="员工详情",
    description="返回工号、姓名、岗位、部门、角色、归档状态与最近一次薪资月份。")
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

@employee_management_router.post('/employees',
    summary='新建员工档案',
    description='工号全局唯一；部门与角色必须存在，否则拒绝写入。')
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

@employee_management_router.patch("/employees/{id}",
    summary="更新员工档案",
    description="局部更新，只处理请求体中出现的字段；提交 archived 即完成归档。")
def patch_employee(data: EmployeeUpdate | None = None, id: int = Path(..., description="员工ID")):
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

@employee_management_router.delete('/employees/{id}',
    summary='归档员工',
    description='软归档，仅置归档标记，历史薪资与考勤记录仍可追溯。')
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

@employee_management_router.get('/employees',
    summary='员工列表',
    description='支持工号精确、姓名模糊、部门与归档状态筛选，分页返回。')
def search_employees(employee_no: str | None = Query(default=None, description="工号，精确匹配"),
    name: str | None = Query(default=None, description="姓名，模糊匹配"),
    department_id: str | None = Query(default=None, description="部门ID"),
    archive: str = Query(default="未归档", description="归档状态：未归档 / 已归档"),
    page: str = Query(default="1", description="页码"),
    page_size: str = Query(default="20", description="每页数量，最多100")):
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
