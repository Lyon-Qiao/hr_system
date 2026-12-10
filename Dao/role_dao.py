from sqlalchemy import func
from sqlalchemy.orm import Session
from model.employees import Employees
from model.roles import Roles

def list_roles(db: Session, skip: int, limit: int):
    roles = db.query(Roles).order_by(Roles.id).offset(skip).limit(limit).all()
    items = []
    for role in roles:
        member_count = db.query(func.count(Employees.id)).filter(
            Employees.role_id == role.id,
            Employees.achieve == "未归档",
        ).scalar() or 0
        items.append({
            "id": role.id,
            "name": role.name,
            "member_count": member_count,
        })
    total = db.query(func.count(Roles.id)).scalar() or 0
    return {"items": items, "total": total}

def create_role(db: Session, name: str):
    """对应 POST /roles：查重并创建角色，返回角色对象和处理状态。"""
    existing_role = db.query(Roles).filter(Roles.name == name).first()
    if existing_role is not None:
        return None, "duplicate"
    role = Roles(name=name)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role, "created"

def get_role_detail(db: Session, role_id: int):
    """对应 GET /roles/{role_id}：返回角色详情或 None。"""
    role = db.query(Roles).filter(Roles.id == role_id).first()
    if role is None:
        return None
    member_count = db.query(func.count(Employees.id)).filter(
        Employees.role_id == role_id,
        Employees.achieve == "未归档",
    ).scalar() or 0
    return {
        "id": role.id,
        "name": role.name,
        "member_count": member_count,
    }

def update_role(db: Session, role_id: int, name: str):
    """对应 PATCH /roles/{role_id}：检查存在和重名，再保存新名称。"""
    role = db.query(Roles).filter(Roles.id == role_id).first()
    if role is None:
        return None, "not_found"
    duplicate_role = db.query(Roles).filter(
        Roles.name == name,
        Roles.id != role_id,
    ).first()
    if duplicate_role is not None:
        return None, "duplicate"
    role.name = name
    db.commit()
    db.refresh(role)
    return role, "updated"

def delete_role(db: Session, role_id: int):
    """对应 DELETE /roles/{role_id}：仍有关联员工时拒绝删除。"""
    role = db.query(Roles).filter(Roles.id == role_id).first()
    if role is None:
        return "not_found"
    employee = db.query(Employees).filter(
        Employees.role_id == role_id
    ).first()
    if employee is not None:
        return "in_use"
    db.delete(role)
    db.commit()
    return "deleted"
