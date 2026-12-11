from fastapi import APIRouter, Depends, Path, Query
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
from api.response import ok, fail

router = APIRouter(tags=["角色管理"])

def valid_role_name(name: str):
    name = name.strip()
    if not name or len(name) > 20:
        return None
    return name

@router.get("",
    response_model=RoleListResponse,
    summary="角色列表",
    description="返回角色及其在职人数，分页。")
def list_roles(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
):
    """角色列表：一次调用对应一个 DAO 列表函数。"""
    result = role_dao.list_roles(
        db,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    return ok(result)

@router.post("",
    response_model=RoleResponse,
    summary="新建角色",
    description="名称全局唯一，长度不超过20字，创建后即可用于员工分配。")
def create_role(payload: RoleCreate, db: Session = Depends(get_db)):
    """新增角色：API 校验名称，DAO 查重并写入数据库。"""
    name = valid_role_name(payload.name)
    if name is None:
        return fail(4222, "角色名称不能为空或超过20字")
    role, status = role_dao.create_role(db, name)
    if status == "duplicate":
        return fail(4009, "角色名称已存在")
    return ok({"id": role.id, "name": role.name}, "成功")

@router.get("/{role_id}",
    response_model=RoleDetailResponse,
    summary="角色详情",
    description="返回角色名称与绑定人数。")
def get_role(role_id: int = Path(..., description="角色ID"), db: Session = Depends(get_db)):
    """角色详情：DAO 一次返回详情字段和在职员工数。"""
    data = role_dao.get_role_detail(db, role_id)
    if data is None:
        return fail(4004, "角色不存在")
    return ok(data)

@router.patch("/{role_id}",
    response_model=RoleResponse,
    summary="修改角色名称",
    description="名称唯一，改名不影响已绑定员工的关联关系。")
def rename_role(payload: RoleUpdate, role_id: int = Path(..., description="角色ID"), db: Session = Depends(get_db)):
    """修改角色名：DAO 负责存在检查、重名检查和提交修改。"""
    name = valid_role_name(payload.name)
    if name is None:
        return fail(4222, "角色名称不能为空或超过20字")
    role, status = role_dao.update_role(db, role_id, name)
    if status == "not_found":
        return fail(4004, "角色不存在")
    if status == "duplicate":
        return fail(4009, "角色名称已存在")
    return ok({"id": role.id, "name": role.name}, "成功")

@router.delete("/{role_id}",
    response_model=RoleDeleteResponse,
    summary="删除角色",
    description="删除前校验是否仍有在职员工绑定，有则拒绝。")
def delete_role(role_id: int = Path(..., description="角色ID"), db: Session = Depends(get_db)):
    """删除角色：DAO 检查员工关联并执行删除。"""
    status = role_dao.delete_role(db, role_id)
    if status == "not_found":
        return fail(4004, "角色不存在")
    if status == "in_use":
        return fail(4009, "仍有员工绑定该角色，不能删除")
    return ok({"deleted": True}, "成功")
