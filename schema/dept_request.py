from typing import List

from pydantic import BaseModel, Field


class DepartmentsBase(BaseModel):
    name: str = Field(description="部门名称")


class DepartmentSimple(BaseModel):
    """用于列表返回"""
    id: int
    name: str
    headcount: int


class DepartmentListData(BaseModel):
    items: List[DepartmentSimple]
    total: int


class DepartmentResponse(BaseModel):
    code: int
    message: str
    data: DepartmentListData


class DepartmentNameData(BaseModel):
    id: int
    name: str


class DepartmentNameResponse(BaseModel):
    code: int
    message: str
    data: DepartmentNameData


class DepartmentInfoData(BaseModel):
    """用于信息返回"""
    id: int
    name: str
    headcount: int
    salary_total: int
    anomaly_employees: int


class DepartmentInfo(BaseModel):
    code: int
    message: str
    data: DepartmentInfoData
