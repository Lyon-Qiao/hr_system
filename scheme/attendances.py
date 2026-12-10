# schema/attendances.py
from pydantic import BaseModel,Field
from typing import Optional
from enums import AttendanceStatus
from datetime import datetime

class AttendanceUpdate(BaseModel):
    status: Optional[AttendanceStatus] = None

class AttendanceCreate(BaseModel):
    employee_id: int = Field(...,description="Employee ID")
    date: datetime = Field(...,description="打卡日期")
    status: AttendanceStatus = Field(...,description='考勤状态')

