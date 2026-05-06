"""
Sync tasks - Replace Power Automate sync flows
Replaces 6 activity sync flows
"""
from celery import Task
from sqlalchemy import select, and_
from datetime import datetime

from app.celery_app import celery_app
from app.core.database import get_sync_session
from app.models.activity import ActivityCentralRepository
from app.models.work_transition import WorkTransition
from app.models.mec import MonthEndChecklist, MECStatus


class DatabaseTask(Task):
    """Base task with database session"""
    _session = None
    
    @property
    def session(self):
        if self._session is None:
            self._session = get_sync_session()
        return self._session
    
    def after_return(self, *args, **kwargs):
        if self._session is not None:
            self._session.close()


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.sync_tasks.sync_activities_to_work_transitions")
def sync_activities_to_work_transitions(self):
    """
    Sync activity data to work transitions
    Replaces: AOSynctoTransitions flow
    Runs every 5 minutes
    """
    session = self.session
    
    try:
        # Get all active work transitions
        transitions = session.execute(
            select(WorkTransition).where(
                WorkTransition.sop_hand_off_status != "Completed",
                WorkTransition.unguided_phase_status != "Trainer - Go-Live"
            )
        ).scalars().all()
        
        sync_count = 0
        for transition in transitions:
            # Get latest activity data
            activity = session.execute(
                select(ActivityCentralRepository).where(
                    ActivityCentralRepository.id == transition.activity_id
                )
            ).scalar_one_or_none()
            
            if activity:
                # Update transition with latest activity data
                updated = False
                if transition.activity_details_level_4 != activity.activity_level_4:
                    transition.activity_details_level_4 = activity.activity_level_4
                    updated = True
                if transition.sop_link != activity.sop_link:
                    transition.sop_link = activity.sop_link
                    updated = True
                if transition.frequency != activity.frequency:
                    transition.frequency = activity.frequency
                    updated = True
                if transition.workday_kpi != activity.workday_kpi:
                    transition.workday_kpi = activity.workday_kpi
                    updated = True
                
                if updated:
                    sync_count += 1
        
        session.commit()
        return {"status": "success", "synced": sync_count}
    
    except Exception as e:
        session.rollback()
        raise e


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.sync_tasks.sync_activities_to_mec")
def sync_activities_to_mec(self):
    """
    Sync activities marked as in_mec to month_end_checklist
    Replaces: AOSynctoMEC flow
    Runs every 10 minutes
    """
    session = self.session
    
    try:
        # Check if MEC is enabled
        mec_status = session.execute(
            select(MECStatus).where(MECStatus.id == 1)
        ).scalar_one_or_none()
        
        if not mec_status or not mec_status.mec_enabled:
            return {"status": "skipped", "reason": "MEC not enabled"}
        
        # Get activities marked for MEC
        activities = session.execute(
            select(ActivityCentralRepository).where(
                ActivityCentralRepository.in_mec == True
            )
        ).scalars().all()
        
        created_count = 0
        for activity in activities:
            # Check if MEC item already exists for current period
            existing = session.execute(
                select(MonthEndChecklist).where(
                    and_(
                        MonthEndChecklist.activity_id == activity.id,
                        MonthEndChecklist.period == mec_status.current_period
                    )
                )
            ).scalar_one_or_none()
            
            if not existing:
                # Create new MEC item
                mec_item = MonthEndChecklist(
                    activity_id=activity.id,
                    data_gathering_id=activity.data_gathering_id,
                    activity_details_level_4=activity.activity_level_4,
                    site_id=activity.site_id,
                    checklist_item_name=activity.activity_level_4,
                    assigned_to_id=activity.current_owner_id,
                    period=mec_status.current_period,
                    checklist_status="Pending"
                )
                session.add(mec_item)
                created_count += 1
        
        session.commit()
        return {"status": "success", "created": created_count}
    
    except Exception as e:
        session.rollback()
        raise e


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.sync_tasks.remove_from_transition_scope")
def remove_from_transition_scope(self, activity_id: int):
    """
    Remove activity from transition scope when conditions met
    Replaces: AODeleteActivityFromTransitionScope flow
    """
    session = self.session
    
    try:
        activity = session.execute(
            select(ActivityCentralRepository).where(
                ActivityCentralRepository.id == activity_id
            )
        ).scalar_one_or_none()
        
        if activity and activity.in_transition_scope:
            # Check if any active transitions exist
            active_transitions = session.execute(
                select(WorkTransition).where(
                    WorkTransition.activity_id == activity_id,
                    WorkTransition.unguided_phase_status != "Trainer - Go-Live"
                )
            ).scalars().all()
            
            if not active_transitions:
                activity.in_transition_scope = False
                session.commit()
                return {"status": "success", "removed": True}
        
        return {"status": "success", "removed": False}
    
    except Exception as e:
        session.rollback()
        raise e


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.sync_tasks.delete_work_transition_on_scope_change")
def delete_work_transition_on_scope_change(self, activity_id: int):
    """
    Delete work transitions when activity removed from transition scope
    Replaces: AODeleteWorkTransitionWhenScopeChanged flow
    """
    session = self.session
    
    try:
        activity = session.execute(
            select(ActivityCentralRepository).where(
                ActivityCentralRepository.id == activity_id
            )
        ).scalar_one_or_none()
        
        if activity and not activity.in_transition_scope:
            # Delete all work transitions for this activity
            transitions = session.execute(
                select(WorkTransition).where(
                    WorkTransition.activity_id == activity_id
                )
            ).scalars().all()
            
            deleted_count = len(transitions)
            for transition in transitions:
                session.delete(transition)
            
            session.commit()
            return {"status": "success", "deleted": deleted_count}
        
        return {"status": "success", "deleted": 0}
    
    except Exception as e:
        session.rollback()
        raise e


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.sync_tasks.delete_mec_items_on_toggle")
def delete_mec_items_on_toggle(self, activity_id: int):
    """
    Delete MEC items when activity removed from MEC
    Replaces: AODeleteMECWhenToggleChanged flow
    """
    session = self.session
    
    try:
        activity = session.execute(
            select(ActivityCentralRepository).where(
                ActivityCentralRepository.id == activity_id
            )
        ).scalar_one_or_none()
        
        if activity and not activity.in_mec:
            # Delete all MEC items for this activity
            mec_items = session.execute(
                select(MonthEndChecklist).where(
                    MonthEndChecklist.activity_id == activity_id
                )
            ).scalars().all()
            
            deleted_count = len(mec_items)
            for item in mec_items:
                session.delete(item)
            
            session.commit()
            return {"status": "success", "deleted": deleted_count}
        
        return {"status": "success", "deleted": 0}
    
    except Exception as e:
        session.rollback()
        raise e
