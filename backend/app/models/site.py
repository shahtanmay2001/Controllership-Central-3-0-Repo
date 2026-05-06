"""
Site Model
Represents site locations
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func

from app.core.database import Base


class Site(Base):
    __tablename__ = "sites"
    
    id = Column(Integer, primary_key=True, index=True)
    site_code = Column(String(50), unique=True, nullable=False, index=True)  # "Entity ID" from SP
    site_name = Column(String(200), nullable=False)  # "Site Name" from SP
    site = Column(String(50))  # Numeric site code ("Site" from SP, e.g. "3015")
    sector = Column(String(100))  # "Sector" from SP (e.g. "INDUSTRIAL_SECTOR")
    segment = Column(String(50), index=True)  # "Segment" from SP (e.g. "MGNA")
    division = Column(String(100))  # "Division" from SP (e.g. "VGNA")
    region = Column(String(50), index=True)  # "Region" from SP
    zone = Column(String(100))  # "Zone" from SP
    country = Column(String(100))  # "Country" from SP
    location = Column(String(100))  # Legacy combined field
    controller_id = Column(String(50))  # "Controller ID" from SP
    controller_name = Column(String(200))  # "Controller Name" from SP
    site_controller_email = Column(String(200))  # "Controller Email" from SP
    tm_email = Column(String(200))  # Team Manager
    pm_email = Column(String(200))  # Project Manager
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Site {self.site_code}: {self.site_name}>"
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "site_code": self.site_code,
            "site_name": self.site_name,
            "site": self.site,
            "sector": self.sector,
            "segment": self.segment,
            "division": self.division,
            "region": self.region,
            "zone": self.zone,
            "country": self.country,
            "location": self.location,
            "controller_id": self.controller_id,
            "controller_name": self.controller_name,
            "site_controller_email": self.site_controller_email,
            "tm_email": self.tm_email,
            "pm_email": self.pm_email,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
