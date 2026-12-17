from sqlalchemy import Column, Integer, String,DateTime,ForeignKey,UniqueConstraint,Boolean
from sqlalchemy import text
# from sqlalchemy.orm import relationship
from database import Base


class AttendanceRecords(Base):
    __tablename__ = 'attendance_records'
    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey('employees.id'), nullable=False)
    department_id = Column(Integer, ForeignKey('departments.id'), nullable=False)
    date = Column(DateTime, nullable=False)
    status = Column(String(50), nullable=False)
    # 软删除标记：False 正常 / True 已删除，不使用物理删除
    deleted = Column(Boolean, nullable=False, default=False,
                     server_default=text("0"), comment="软删除标记")

    __table_args__ = (UniqueConstraint('employee_id', 'date', name='uq_emp_date'),)
