"""
Import Activities Central Repository
"""
import logging
from sqlalchemy.orm import Session
from typing import Dict

from app.models.activity import ActivityCentralRepository
from .import_utils import (
    read_csv_file, ImportProgress, clean_string, safe_int,
    safe_float, safe_bool, validate_required_fields
)

logger = logging.getLogger(__name__)


def import_activities(
    session: Session,
    csv_path: str,
    site_map: Dict[str, int],
    employee_map: Dict[str, int]
) -> Dict[str, int]:
    """
    Import activities from Central Repository CSV
    
    Args:
        session: Database session
        csv_path: Path to Activities CSV file
        site_map: Site name to ID mapping
        employee_map: Employee name to ID mapping
        
    Returns:
        Dictionary mapping data_gathering_id to activity ID
    """
    logger.info("Importing activities...")
    
    rows = read_csv_file(csv_path)
    progress = ImportProgress(len(rows), "Activities")
    
    activity_map = {}
    batch_size = 500
    batch = []
    
    for idx, row in enumerate(rows, 1):
        try:
            # Extract required fields
            data_gathering_id = clean_string(row.get('Data Gathering ID'))
            
            if not data_gathering_id:
                progress.add_error(idx, "Missing Data Gathering ID")
                continue
            
            # Get foreign keys
            site_name = clean_string(row.get('Site'))
            owner_name = clean_string(row.get('Current Owner'))
            
            site_id = site_map.get(site_name) if site_name else None
            current_owner_id = employee_map.get(owner_name) if owner_name else None
            
            # Build activity data
            activity_data = {
                'data_gathering_id': data_gathering_id,
                'site_id': site_id,
                'site_name': site_name,
                'region': clean_string(row.get('Region')),
                'segment': clean_string(row.get('Segment')),
                
                # Activity hierarchy
                'activity_level_1': clean_string(row.get('Activity Level 1')),
                'activity_level_2': clean_string(row.get('Activity Level 2')),
                'activity_level_3': clean_string(row.get('Activity Level 3')),
                'activity_level_4': clean_string(row.get('Activity Details')),
                
                # Ownership
                'current_owner_id': current_owner_id,
                'current_owner_name': owner_name,
                
                # Timing
                'frequency': clean_string(row.get('Frequency')),
                'workday_kpi': safe_float(row.get('Workday KPI')),
                
                # Classification
                'north_star': clean_string(row.get('North Star')),
                'process': clean_string(row.get('Process')),
                'sub_process': clean_string(row.get('Sub Process')),
                'controls': clean_string(row.get('Controls')),
                'financial_statement': clean_string(row.get('Financial Statement')),
                
                # Documentation
                'sop_link': clean_string(row.get('SOP Link')),
                
                # Scope flags
                'in_transition_scope': safe_bool(row.get('In Transition Scope')),
                'in_mec': safe_bool(row.get('In MEC')),
                
                # Additional fields
                'comments': clean_string(row.get('Comments')),
            }
            
            # Check if activity already exists
            existing = session.query(ActivityCentralRepository).filter_by(
                data_gathering_id=data_gathering_id
            ).first()
            
            if existing:
                # Update existing activity
                for key, value in activity_data.items():
                    if value is not None:
                        setattr(existing, key, value)
                activity_map[data_gathering_id] = existing.id
            else:
                # Add to batch for insert
                activity = ActivityCentralRepository(**activity_data)
                batch.append(activity)
            
            # Insert batch when reaches batch_size
            if len(batch) >= batch_size:
                session.add_all(batch)
                session.flush()
                for activity in batch:
                    activity_map[activity.data_gathering_id] = activity.id
                batch = []
                logger.info(f"Inserted batch of {batch_size} activities")
            
            progress.update()
            
        except Exception as e:
            progress.add_error(idx, str(e))
            session.rollback()
    
    # Insert remaining batch
    if batch:
        session.add_all(batch)
        session.flush()
        for activity in batch:
            activity_map[activity.data_gathering_id] = activity.id
    
    session.commit()
    progress.complete()
    
    logger.info(f"Activities imported: {len(activity_map)}")
    
    return activity_map
