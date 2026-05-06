"""
Request processing tasks
Replaces 28 update request flows (14 add + 14 edit flows)
"""
from celery import Task
from sqlalchemy import select
from datetime import datetime
import json

from app.celery_app import celery_app
from app.core.database import get_sync_session
from app.models.activity import ActivityCentralRepository
from app.models.work_transition import WorkTransition
from app.models.employee import Employee
from app.models.site import Site
from app.models.master_data import Project, Control
from app.models.update_requests import (
    CentralRepositoryUpdateRequest,
    WorkTransitionUpdateRequest,
    EmployeeUpdateRequest,
)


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


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.request_tasks.process_activity_update_request")
def process_activity_update_request(self, request_id: int, approved_by: str):
    """
    Process approved activity update request
    Replaces: 14 AOAdd* and 14 AOEdit* flows
    """
    session = self.session
    
    try:
        # Get request
        request = session.execute(
            select(CentralRepositoryUpdateRequest).where(
                CentralRepositoryUpdateRequest.id == request_id
            )
        ).scalar_one_or_none()
        
        if not request or request.request_status != "Approved":
            return {"status": "error", "message": "Request not found or not approved"}
        
        # Parse request data
        data = request.request_data
        
        # Get activity
        activity = session.execute(
            select(ActivityCentralRepository).where(
                ActivityCentralRepository.id == request.activity_id
            )
        ).scalar_one_or_none()
        
        if not activity:
            request.request_status = "Failed"
            request.review_notes = "Activity not found"
            session.commit()
            return {"status": "error", "message": "Activity not found"}
        
        # Apply updates based on request type
        if request.request_type == "Location":
            activity.site_id = data.get("site_id")
            activity.segment = data.get("segment")
            activity.region = data.get("region")
            activity.location = data.get("location")
        
        elif request.request_type == "Time":
            activity.frequency = data.get("frequency")
            activity.workday_kpi = data.get("workday_kpi")
            activity.time_kpi = data.get("time_kpi")
            activity.week = data.get("week")
            activity.total_estimated_time_minutes = data.get("total_estimated_time_minutes")
            activity.estimated_time_hours_per_frequency = data.get("estimated_time_hours_per_frequency")
        
        elif request.request_type == "Process/Subprocess":
            activity.activity_level_1 = data.get("activity_level_1")
            activity.activity_level_2 = data.get("activity_level_2")
            activity.activity_level_3 = data.get("activity_level_3")
            activity.activity_level_4 = data.get("activity_level_4")
        
        elif request.request_type == "Controls":
            activity.controls = data.get("controls")
        
        elif request.request_type == "Ownership":
            activity.current_owner_id = data.get("current_owner_id")
            activity.current_owner_email = data.get("current_owner_email")
            activity.current_team_owner = data.get("current_team_owner")
        
        elif request.request_type == "SOP":
            activity.sop_link = data.get("sop_link")
        
        elif request.request_type == "North Star":
            activity.north_star = data.get("north_star")
        
        elif request.request_type == "Financial Statement Category":
            activity.financial_statement_category = data.get("financial_statement_category")
        
        elif request.request_type == "Month End":
            activity.in_mec = data.get("in_mec", False)
        
        activity.updated_by = approved_by
        request.request_status = "Completed"
        request.reviewed_at = datetime.utcnow()
        
        session.commit()
        return {"status": "success", "activity_id": activity.id}
    
    except Exception as e:
        session.rollback()
        raise e


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.request_tasks.process_work_transition_update_request")
def process_work_transition_update_request(self, request_id: int, approved_by: str):
    """
    Process approved work transition update request
    """
    session = self.session
    
    try:
        request = session.execute(
            select(WorkTransitionUpdateRequest).where(
                WorkTransitionUpdateRequest.id == request_id
            )
        ).scalar_one_or_none()
        
        if not request or request.request_status != "Approved":
            return {"status": "error", "message": "Request not found or not approved"}
        
        data = request.request_data
        
        transition = session.execute(
            select(WorkTransition).where(
                WorkTransition.id == request.work_transition_id
            )
        ).scalar_one_or_none()
        
        if not transition:
            request.request_status = "Failed"
            request.review_notes = "Work transition not found"
            session.commit()
            return {"status": "error", "message": "Work transition not found"}
        
        # Apply updates based on request type
        if request.request_type == "Process/SubProcess":
            transition.future_team_process = data.get("future_team_process")
            transition.future_team_subprocess = data.get("future_team_subprocess")
        
        elif request.request_type == "Time":
            transition.frequency = data.get("frequency")
            transition.workday_kpi = data.get("workday_kpi")
            transition.time_kpi = data.get("time_kpi")
            transition.week = data.get("week")
        
        elif request.request_type == "Ownership":
            transition.future_owner_id = data.get("future_owner_id")
            transition.future_owner_email = data.get("future_owner_email")
            transition.future_team_owner = data.get("future_team_owner")
        
        elif request.request_type == "SOP":
            transition.sop_link = data.get("sop_link")
        
        elif request.request_type == "Transition Phases":
            if "sop_hand_off_status" in data:
                transition.sop_hand_off_status = data["sop_hand_off_status"]
            if "guided_phase_status" in data:
                transition.guided_phase_status = data["guided_phase_status"]
            if "unguided_phase_status" in data:
                transition.unguided_phase_status = data["unguided_phase_status"]
            if "cross_training_status" in data:
                transition.cross_training_status = data["cross_training_status"]
            if "sop_approval_status" in data:
                transition.sop_approval_status = data["sop_approval_status"]
        
        request.request_status = "Completed"
        request.reviewed_at = datetime.utcnow()
        
        session.commit()
        return {"status": "success", "transition_id": transition.id}
    
    except Exception as e:
        session.rollback()
        raise e


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.request_tasks.process_employee_update_request")
def process_employee_update_request(self, request_id: int, approved_by: str):
    """
    Process approved employee update request
    Replaces: AOAddNewUser, AOEditUser flows
    """
    session = self.session
    
    try:
        request = session.execute(
            select(EmployeeUpdateRequest).where(
                EmployeeUpdateRequest.id == request_id
            )
        ).scalar_one_or_none()
        
        if not request or request.request_status != "Approved":
            return {"status": "error", "message": "Request not found or not approved"}
        
        data = request.request_data
        
        if request.request_type == "New User":
            # Create new employee
            employee = Employee(
                employee_number=data["employee_number"],
                employee_name=data["employee_name"],
                employee_email=data["employee_email"],
                user_type=data.get("user_type"),
                role_id=data.get("role_id"),
                team_id=data.get("team_id"),
                location=data.get("location"),
                manager_email=data.get("manager_email"),
                is_active=True
            )
            session.add(employee)
        else:
            # Update existing employee
            employee = session.execute(
                select(Employee).where(Employee.id == request.employee_id)
            ).scalar_one_or_none()
            
            if not employee:
                request.request_status = "Failed"
                request.review_notes = "Employee not found"
                session.commit()
                return {"status": "error", "message": "Employee not found"}
            
            # Apply updates
            for key, value in data.items():
                if hasattr(employee, key):
                    setattr(employee, key, value)
        
        request.request_status = "Completed"
        request.reviewed_at = datetime.utcnow()
        
        session.commit()
        return {"status": "success"}
    
    except Exception as e:
        session.rollback()
        raise e


@celery_app.task(base=DatabaseTask, bind=True, name="app.background_jobs.request_tasks.process_bulk_excel_upload")
def process_bulk_excel_upload(self, file_path: str, request_type: str, uploaded_by: str):
    """
    Process bulk Excel upload for activities
    Replaces: AONewActivitiesUpload flow
    """
    session = self.session
    
    try:
        import pandas as pd
        
        # Read Excel file
        df = pd.read_excel(file_path)
        
        created_count = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Create new activity from row
                activity = ActivityCentralRepository(
                    data_gathering_id=row.get("data_gathering_id"),
                    activity_level_1=row.get("activity_level_1"),
                    activity_level_2=row.get("activity_level_2"),
                    activity_level_3=row.get("activity_level_3"),
                    activity_level_4=row.get("activity_level_4"),
                    segment=row.get("segment"),
                    region=row.get("region"),
                    location=row.get("location"),
                    current_team_owner=row.get("current_team_owner"),
                    current_owner_email=row.get("current_owner_email"),
                    frequency=row.get("frequency"),
                    created_by=uploaded_by
                )
                session.add(activity)
                created_count += 1
            
            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")
        
        session.commit()
        return {
            "status": "success",
            "created": created_count,
            "errors": errors
        }
    
    except Exception as e:
        session.rollback()
        raise e
