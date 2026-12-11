from typing import List

from pydantic import BaseModel, Field


class DepartmentsBase(BaseModel):
    name: str = Field(description="部门名称")


class DepartmentSimple(BaseModel):
    """用于列表返回"""
    id: int
    name: str
    headcount: int

class DepartmentResponse(BaseModel):
    items: List[DepartmentSimple]
    total: int

class DepartmentNameResponse(BaseModel):
    id: int
    name: str

class DepartmentInfo(BaseModel):
    """用于信息返回"""
    id: int
    name: str
    headcount: int
    salary_total: int
    anomaly_employees: int
