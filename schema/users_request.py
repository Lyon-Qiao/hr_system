from typing import Optional
from pydantic import BaseModel, Field


class SalaryCreate(BaseModel):
    employee_id: int
    month: str
    amount: int


class SalaryUpdate(BaseModel):
    amount: int = Field(ge=0, description="更正后的金额")


class SalaryQuery(BaseModel):
    employee_id: Optional[int] = None
    department_id: Optional[int] = None
    month: Optional[str] = None
    min_amount: Optional[int] = None
    max_amount: Optional[int] = None
    page: Optional[int] = Field(default=1, ge=1, description="页码，从1开始")
    page_size: Optional[int] = Field(default=10, ge=1, le=100, description="每页条数，最大100")
