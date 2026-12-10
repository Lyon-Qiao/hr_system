from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base


class Roles(Base):
    __tablename__ = 'roles'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, comment="角色")
    employees = relationship("Employees", back_populates="role")