"""
Employee Model
Represents users in the system
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Employee(Base):
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_number = Column(String(50), unique=True, nullable=False, index=True)
    employee_name = Column(String(200), nullable=False)
    employee_email = Column(String(200), unique=True, nullable=False, index=True)
    user_type = Column(String(50))  # Admin, User, Manager
    role_id = Column(Integer, ForeignKey("roles.id"))
    team_id = Column(Integer, ForeignKey("teams.id"))
    location = Column(String(100))
    manager_email = Column(String(200))
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    # role = relationship("Role", back_populates="employees")
    # team = relationship("Team", back_populates="employees")
    # sessions = relationship("UserSession", back_populates="employee")
    
    def __repr__(self):
        return f"<Employee {self.employee_number}: {self.employee_name}>"
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "employee_number": self.employee_number,
            "employee_name": self.employee_name,
            "employee_email": self.employee_email,
            "user_type": self.user_type,
            "role_id": self.role_id,
            "team_id": self.team_id,
            "location": self.location,
            "manager_email": self.manager_email,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
