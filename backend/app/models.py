from sqlalchemy import Column, Integer, String, Numeric, Date, ForeignKey
from sqlalchemy.orm import relationship
from db import Base

class Employee(Base):
    __tablename__ = 'employees'

    emp_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    dept_id = Column(Integer, ForeignKey('departments.dept_id'))
    position = Column(String)
    annual_salary = Column(Numeric)
    join_date = Column(Date)
    office_location = Column(String)

    department = relationship("Department", back_populates="employees")

class Department(Base):
    __tablename__ = 'departments'

    dept_id = Column(Integer, primary_key=True, index=True)
    dept_name = Column(String, index=True)
    manager_id = Column(Integer)

    employees = relationship("Employee", back_populates="department")