"""
Activity Sync Service
Automatically synchronizes Activity changes to WorkTransitions

When an Activity is updated, this service ensures that:
1. All linked WorkTransition records are updated with the new activity data

This mirrors the Power Apps behavior where changes flow automatically.

Note: MonthEndChecklist sync is disabled because the current database schema
doesn't link MEC items to activities (no activity_id column).
"""
import logging
from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.models.activity import ActivityCentralRepository
from app.models.work_transition import WorkTransition
# MonthEndChecklist from support.py doesn't have activity_id - no sync possible

logger = logging.getLogger(__name__)


# Fields that should sync from Activity to WorkTransition
ACTIVITY_TO_WORK_TRANSITION_FIELDS = {
    # Activity field -> WorkTransition field
    "line_number": "line_number",
    "activity_description": "activity_description",
    "site_code": "site_code",
    "site_name": "site_name", 
    "region": "region",
    "segment": "segment",
    "current_team_owner": "current_team_owner",
    "employee_id": "current_owner_id",
    "activity_type": "process",
    "sub_activity": "subprocess",
    "sop_link": "sop_link",
    "frequency": "frequency",
    "workday_kpi": "workday_kpi",
    "time_kpi": "time_kpi",
    "week": "week_field",
    "total_estimated_time": "total_estimated_time",
    "est_time": "est_time",
    "first_owner": "from_owner",
    "first_owner_email": "from_owner_email",
}

# MonthEndChecklist sync is disabled - table doesn't have activity_id


async def sync_activity_to_work_transitions(
    db: AsyncSession,
    activity: ActivityCentralRepository,
    updated_fields: Optional[Dict[str, Any]] = None,
    updated_by: str = "system"
) -> int:
    """
    Sync activity changes to all linked WorkTransition records.
    
    Args:
        db: Database session
        activity: The updated activity
        updated_fields: Dict of field names that were updated (optional, syncs all if None)
        updated_by: User who made the update
    
    Returns:
        Number of WorkTransition records updated
    """
    # Build the update values
    update_values = {}
    
    for activity_field, wt_field in ACTIVITY_TO_WORK_TRANSITION_FIELDS.items():
        # If we have a list of updated fields, only sync those
        if updated_fields is not None and activity_field not in updated_fields:
            continue
            
        value = getattr(activity, activity_field, None)
        if value is not None:
            update_values[wt_field] = value
    
    if not update_values:
        logger.debug(f"No fields to sync for activity {activity.id}")
        return 0
    
    # Add metadata
    update_values["updated_by"] = updated_by
    
    # Find and update all WorkTransitions linked to this activity
    # Link by activity_id or by line_number
    result = await db.execute(
        update(WorkTransition)
        .where(
            (WorkTransition.activity_id == activity.id) | 
            (WorkTransition.line_number == activity.line_number)
        )
        .values(**update_values)
    )
    
    updated_count = result.rowcount
    
    if updated_count > 0:
        logger.info(
            f"Synced activity {activity.line_number} (id={activity.id}) to {updated_count} WorkTransition records. "
            f"Fields updated: {list(update_values.keys())}"
        )
    
    return updated_count


async def sync_activity_to_mec(
    db: AsyncSession,
    activity: ActivityCentralRepository,
    updated_fields: Optional[Dict[str, Any]] = None,
    updated_by: str = "system"
) -> int:
    """
    Sync activity changes to all linked MonthEndChecklist records.
    
    NOTE: Currently disabled - the MonthEndChecklist table doesn't have
    activity_id or data_gathering_id columns to link to activities.
    This would need a schema migration to enable.
    
    Returns:
        Always returns 0 (no records updated)
    """
    logger.debug(
        f"MEC sync disabled - schema doesn't support activity linking. "
        f"Activity {activity.id} not synced to MEC."
    )
    return 0


async def sync_activity_changes(
    db: AsyncSession,
    activity: ActivityCentralRepository,
    updated_fields: Optional[Dict[str, Any]] = None,
    updated_by: str = "system"
) -> Dict[str, int]:
    """
    Main sync function - syncs activity changes to both WorkTransitions and MEC.
    
    This should be called after any activity update to ensure data consistency.
    
    Args:
        db: Database session
        activity: The updated activity
        updated_fields: Dict of field names that were updated (optional, syncs all if None)
        updated_by: User who made the update
    
    Returns:
        Dict with counts of updated records: {"work_transitions": n, "mec": m}
    """
    wt_count = await sync_activity_to_work_transitions(
        db, activity, updated_fields, updated_by
    )
    
    mec_count = await sync_activity_to_mec(
        db, activity, updated_fields, updated_by
    )
    
    return {
        "work_transitions": wt_count,
        "mec": mec_count
    }


async def get_sync_preview(
    db: AsyncSession,
    activity_id: int
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Preview what records would be affected by syncing this activity.
    Useful for UI confirmation before applying changes.
    
    Returns:
        Dict with lists of affected records
    """
    # Get the activity
    result = await db.execute(
        select(ActivityCentralRepository).where(
            ActivityCentralRepository.id == activity_id
        )
    )
    activity = result.scalar_one_or_none()
    
    if not activity:
        return {"work_transitions": [], "mec": []}
    
    # Find linked WorkTransitions
    wt_result = await db.execute(
        select(WorkTransition).where(
            (WorkTransition.activity_id == activity_id) |
            (WorkTransition.line_number == activity.line_number)
        )
    )
    work_transitions = wt_result.scalars().all()
    
    # MEC sync is disabled - schema doesn't support activity linking
    
    return {
        "work_transitions": [
            {"id": wt.id, "line_number": wt.line_number, "phase": wt.phase}
            for wt in work_transitions
        ],
        "mec": []  # Disabled - no activity_id in MEC schema
    }
