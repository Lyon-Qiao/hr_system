from sqlalchemy import Column, Integer, String,DateTime,ForeignKey,UniqueConstraint
from sqlalchemy.orm import relationship
from database import Base

# class Employees(Base):
#     __tablename__ = 'employees'
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     name = Column(String(50), nullable=False, unique=True, comment="员工姓名")
#     title = Column(String(50), comment="岗位")
#     achieve = Column(String(50), comment="归档状态")
#
#     dept_id = Column(Integer, ForeignKey('departments.id'), nullable=False)
#     role_id = Column(Integer, ForeignKey('roles.id'), nullable=False)
#
#     department = relationship("Departments", back_populates="employees")
#     role = relationship("Roles", back_populates="employees")

class Employees(Base):
    __tablename__ = 'employees'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, comment="员工姓名")
    position = Column( String(50), comment="岗位")
    achieve = Column(String(50), comment="归档状态")
    employee_no = Column(String(50),unique=True,comment="工号") #部门id+个人id
    dept_id = Column(Integer, ForeignKey('departments.id'), nullable=False)
    role_id = Column(Integer, ForeignKey('roles.id'), nullable=False)

    department = relationship("Departments", back_populates="employees")
    role = relationship("Roles", back_populates="employees")