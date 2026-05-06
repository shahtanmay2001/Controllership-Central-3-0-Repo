"""
Project model
Replaces Projects.csv (42 records)
"""
from sqlalchemy import Column, String, Boolean, Date, Text

from app.models.base import BaseModel


class Project(BaseModel):
    """Project model"""
    __tablename__ = "projects"
    
    # Core Fields
    project_code = Column(String(50), unique=True, nullable=False, index=True)
    project_name = Column(String(200), nullable=False)
    
    # Ownership & Status
    project_owner_email = Column(String(200))
    status = Column(String(50), index=True)  # Active, Completed, On Hold
    
    # Dates
    start_date = Column(Date)
    end_date = Column(Date)
    
    # Details
    description = Column(Text)
    
    # Status
    is_active = Column(Boolean, default=True, index=True)
    
    def __repr__(self):
        return f"<Project {self.project_code}: {self.project_name}>"


class Control(BaseModel):
    """Financial Control model (SOX Controls)"""
    __tablename__ = "controls"
    
    # Core Fields
    control_code = Column(String(50), unique=True, nullable=False, index=True)
    control_name = Column(String(500), nullable=False)
    
    # Classification
    control_profile = Column(String(100))
    control_category = Column(String(100), index=True)  # IN, OC, PP, FN, HR, etc.
    
    # Details
    description = Column(Text)
    
    # Status
    is_active = Column(Boolean, default=True, index=True)
    
    def __repr__(self):
        return f"<Control {self.control_code}>"


class Team(BaseModel):
    """Team model"""
    __tablename__ = "teams"
    
    team_code = Column(String(50), unique=True, nullable=False, index=True)
    team_name = Column(String(200), nullable=False)
    description = Column(Text)
    is_active = Column(Boolean, default=True, index=True)
    
    # Relationships
    employees = relationship("Employee", back_populates="team")
    
    def __repr__(self):
        return f"<Team {self.team_code}: {self.team_name}>"


class Role(BaseModel):
    """Role model for RBAC"""
    __tablename__ = "roles"
    
    role_code = Column(String(50), unique=True, nullable=False, index=True)
    role_name = Column(String(100), nullable=False)
    permissions = Column(Text)  # JSON array of permissions
    is_active = Column(Boolean, default=True, index=True)
    
    # Relationships
    employees = relationship("Employee", back_populates="role")
    
    def __repr__(self):
        return f"<Role {self.role_code}: {self.role_name}>"
