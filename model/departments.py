from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base


class Departments(Base):
    __tablename__ = 'departments'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True, comment="部门名称")
    employees = relationship("Employees", back_populates="department")