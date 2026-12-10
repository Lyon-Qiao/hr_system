from fastapi import HTTPException
from typing import Optional
from pydantic import BaseModel, Field, field_validator
from datetime import date, datetime
class Departments(BaseModel):
    id: int
    name: str = Field(max_length=50)


class Roles(BaseModel):
    id: int
    name: str = Field(max_length=50)


class Employees(BaseModel):
    id: int
    name: str = Field(max_length=50)
    title:str = Field(max_length=50)
    achieve:str = Field(max_length=50)
    dept_id:int
    role_id:int


class Salaries(BaseModel):
    id: int
    employee_id:int
    department_id:int
    #校验年月输入格式
    month:str = Field(pattern=r"^\d{4}-\d{2}$", description="格式：2026-12")
    monthly_amount:int = Field(gt=0)
    #校验年月输入不能是未来年月
    @field_validator("month")
    def month_str_validator(cls, v):
        input_datetime = datetime.strptime(v, "%Y-%m").date()#只取年份和月份
        today = datetime.now().date()
        if input_datetime > today:
            raise HTTPException(status_code=4222,detail="月份格式违法")
        return v

    @field_validator("monthly_amount")
    def month_amount_validator(cls, v):
        if v < 0:
            raise HTTPException(status_code=4222,detail="金额违法")
        return v

class AttendanceRecords(BaseModel):
    id: int
    employee_id:int
    department_id:int
    date:date
    status:str = Field(max_length=50)
    #检验不能是未来日期
    @field_validator("date")
    def date_str_validator(cls, v):
        today = date.today()
        if v > today:
            raise HTTPException(status_code=4222,detail="日期格式违法")
        return v

class SalaryCreate(BaseModel):
    employee_id: int
    month: str
    amount: int

class SalaryQuery(BaseModel):
    employee_id: Optional[int] = None
    department_id: Optional[int] = None
    month: Optional[str] = None
    min_amount: Optional[int] = None
    max_amount: Optional[int] = None
    page: Optional[int] = Field(default=1, ge=1, description="页码，从1开始")
    page_size: Optional[int] = Field(default=10, ge=1, le=100, description="每页条数，最大100")




