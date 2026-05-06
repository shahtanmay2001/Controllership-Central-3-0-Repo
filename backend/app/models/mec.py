"""
Month End Checklist (MEC) models
"""
from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Boolean, CheckConstraint
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class MECStatus(BaseModel):
    """
    MEC Status - Global toggle for Month End Checklist
    Only 1 row allowed (id=1)
    """
    __tablename__ = "mec_status"
    
    # Override id to be fixed at 1
    id = Column(Integer, primary_key=True, default=1)
    
    mec_enabled = Column(Boolean, default=False, nullable=False)
    current_period = Column(String(50))  # e.g., "Jan 2026"
    updated_by = Column(String(200))
    updated_at = Column(DateTime)
    
    __table_args__ = (
        CheckConstraint('id = 1', name='chk_single_row'),
    )
    
    def __repr__(self):
        return f"<MECStatus enabled={self.mec_enabled} period={self.current_period}>"


class MonthEndChecklist(BaseModel):
    """
    Month End Checklist items
    Created when MEC is enabled for eligible activities
    """
    __tablename__ = "month_end_checklist"
    
    # Activity Reference
    activity_id = Column(Integer, ForeignKey("activities_central_repository.id"), nullable=False, index=True)
    
    # Activity Snapshot
    data_gathering_id = Column(String(100))
    activity_details_level_4 = Column(String(500))
    site_id = Column(Integer, ForeignKey("sites.id"), index=True)
    
    # MEC Specific
    checklist_item_name = Column(String(500))
    checklist_status = Column(String(50), default='Pending', index=True)  # Pending, In Progress, Completed
    assigned_to_id = Column(Integer, ForeignKey("employees.id"), index=True)
    due_date = Column(Date)
    completed_date = Column(Date)
    
    # Period
    period = Column(String(50), index=True)  # e.g., "Jan 2026"
    
    # Relationships
    activity = relationship("ActivityCentralRepository", back_populates="mec_items")
    site = relationship("Site", back_populates="mec_items")
    assigned_to = relationship("Employee")
    
    def __repr__(self):
        return f"<MECItem {self.data_gathering_id} - {self.period}>"
