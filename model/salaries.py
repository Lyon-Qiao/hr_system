from sqlalchemy import Column, Integer, String,DateTime,ForeignKey,UniqueConstraint
from sqlalchemy.orm import relationship
from database import Base


class Salaries(Base):
    __tablename__ = 'salaries'
    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey('employees.id'), nullable=False)
    department_id = Column(Integer, ForeignKey('departments.id'), nullable=False)
    month = Column(String(7), nullable=False, comment="如 2023-10")
    monthly_amount = Column(Integer, nullable=False)

    __table_args__ = (UniqueConstraint('employee_id', 'month', name='uq_emp_month'),)