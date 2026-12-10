from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from Dao import role_dao
from database import get_db
from schema.role_schema import (
    RoleCreate,
    RoleDeleteResponse,
    RoleDetailResponse,
    RoleListResponse,
    RoleResponse,
    RoleUpdate,
)
router = APIRouter()

def error_response(http_status: int, code: int, message: str):
    return JSONResponse(
        status_code=http_status,
        content={"code": code, "message": message},
    )

def valid_role_name(name: str):
    name = name.strip()
    if not name or len(name) > 20:
        return None
    return name
@router.get("/", response_model=RoleListResponse)

def list_roles(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """角色列表：一次调用对应一个 DAO 列表函数。"""
    result = role_dao.list_roles(
        db,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    return {"code": 2000, "message": "成功", "data": result}
@router.post("/", response_model=RoleResponse)

def create_role(payload: RoleCreate, db: Session = Depends(get_db)):
    """新增角色：API 校验名称，DAO 查重并写入数据库。"""
    name = valid_role_name(payload.name)
    if name is None:
        return error_response(422, 4222, "角色名称不能为空或超过20字")
    role, status = role_dao.create_role(db, name)
    if status == "duplicate":
        return error_response(409, 4009, "角色名称已存在")
    return {
        "code": 2000,
        "message": "成功",
        "data": {"id": role.id, "name": role.name},
    }
@router.get("/{role_id}", response_model=RoleDetailResponse)

def get_role(role_id: int, db: Session = Depends(get_db)):
    """角色详情：DAO 一次返回详情字段和在职员工数。"""
    data = role_dao.get_role_detail(db, role_id)
    if data is None:
        return error_response(404, 4004, "角色不存在")
    return {"code": 2000, "message": "成功", "data": data}
@router.patch("/{role_id}", response_model=RoleResponse)

def rename_role(role_id: int, payload: RoleUpdate, db: Session = Depends(get_db)):
    """修改角色名：DAO 负责存在检查、重名检查和提交修改。"""
    name = valid_role_name(payload.name)
    if name is None:
        return error_response(422, 4222, "角色名称不能为空或超过20字")
    role, status = role_dao.update_role(db, role_id, name)
    if status == "not_found":
        return error_response(404, 4004, "角色不存在")
    if status == "duplicate":
        return error_response(409, 4009, "角色名称已存在")
    return {
        "code": 2000,
        "message": "成功",
        "data": {"id": role.id, "name": role.name},
    }
@router.delete("/{role_id}", response_model=RoleDeleteResponse)

def delete_role(role_id: int, db: Session = Depends(get_db)):
    """删除角色：DAO 检查员工关联并执行删除。"""
    status = role_dao.delete_role(db, role_id)
    if status == "not_found":
        return error_response(404, 4004, "角色不存在")
    if status == "in_use":
        return error_response(409, 4009, "仍有员工绑定该角色，不能删除")
    return {
        "code": 2000,
        "message": "成功",
        "data": {"deleted": True},
    }
