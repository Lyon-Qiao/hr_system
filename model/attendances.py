from sqlalchemy import Column, Integer, String,DateTime,ForeignKey,UniqueConstraint
# from sqlalchemy.orm import relationship
from database import Base


class AttendanceRecords(Base):
    __tablename__ = 'attendance_records'
    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey('employees.id'), nullable=False)
    department_id = Column(Integer, ForeignKey('departments.id'), nullable=False)
    date = Column(DateTime, nullable=False)
    status = Column(String(50), nullable=False)

    __table_args__ = (UniqueConstraint('employee_id', 'date', name='uq_emp_date'),)
