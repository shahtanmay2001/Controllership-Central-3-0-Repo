"""
Data Import Script for Controllership Central
Imports data from CSV files into the database
"""
import asyncio
import csv
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import sys

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session, init_db
from app.core.config import settings
from app.core.security import get_password_hash
from app.models.role import Role
from app.models.team import Team
from app.models.site import Site
from app.models.employee import Employee
from app.models.project import Project
from app.models.control import Control
from app.models.activity import ActivityCentralRepository
from app.models.issue_log import IssueLog

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# CSV file paths
CSV_BASE_PATH = Path(__file__).parent.parent
CSV_FILES = {
    'roles': 'Role.csv',
    'teams': 'Teams.csv',
    'sites': 'Sites.csv',
    'employees': 'Employee (1).csv',
    'projects': 'Projects.csv',
    'controls': 'Controls.csv',
    'activities': 'Activities Central Repository.csv',
    'issues': 'Issue Log.csv',
}

# Caches for lookups
role_cache: Dict[str, int] = {}
team_cache: Dict[str, int] = {}
site_cache: Dict[str, int] = {}
employee_cache: Dict[str, int] = {}
project_cache: Dict[str, int] = {}
control_cache: Dict[str, int] = {}


def parse_date(date_str: Optional[str]) -> Optional[datetime]:
    """Parse date string to datetime object"""
    if not date_str or date_str.strip() == '':
        return None
    
    # Try different date formats
    formats = [
        '%m/%d/%Y %I:%M %p',  # 3/20/2025 1:39 PM
        '%m/%d/%Y',           # 3/20/2025
        '%d-%m-%Y %H:%M',     # 09-03-2025 19:44
        '%Y-%m-%d',           # 2025-03-20
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    
    logger.warning(f"Could not parse date: {date_str}")
    return None


def safe_int(value: Any) -> Optional[int]:
    """Safely convert to int"""
    if not value or str(value).strip() == '':
        return None
    try:
        return int(str(value).strip())
    except (ValueError, TypeError):
        return None


def safe_float(value: Any) -> Optional[float]:
    """Safely convert to float"""
    if not value or str(value).strip() == '':
        return None
    try:
        return float(str(value).strip())
    except (ValueError, TypeError):
        return None


def safe_str(value: Any) -> Optional[str]:
    """Safely convert to string"""
    if not value:
        return None
    result = str(value).strip()
    return result if result else None


async def import_roles(session: AsyncSession) -> None:
    """Import roles from CSV"""
    logger.info("Importing roles...")
    csv_path = CSV_BASE_PATH / CSV_FILES['roles']
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        
        for row in reader:
            role_id = safe_int(row.get('ID'))
            role_title = safe_str(row.get('Role Title'))
            
            if not role_id or not role_title:
                continue
            
            # Check if exists
            result = await session.execute(
                select(Role).where(Role.id == role_id)
            )
            existing = result.scalar_one_or_none()
            
            if not existing:
                role = Role(
                    id=role_id,
                    role_title=role_title,
                    lws=safe_str(row.get('LWS'))
                )
                session.add(role)
                count += 1
                role_cache[role_title] = role_id
            else:
                role_cache[existing.role_title] = existing.id
        
        await session.commit()
        logger.info(f"Imported {count} roles")


async def import_teams(session: AsyncSession) -> None:
    """Import teams from CSV"""
    logger.info("Importing teams...")
    csv_path = CSV_BASE_PATH / CSV_FILES['teams']
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        
        for row in reader:
            team_id = safe_int(row.get('ID'))
            workstream = safe_str(row.get('Workstream'))
            
            if not team_id or not workstream:
                continue
            
            # Check if exists
            result = await session.execute(
                select(Team).where(Team.id == team_id)
            )
            existing = result.scalar_one_or_none()
            
            if not existing:
                team = Team(
                    id=team_id,
                    workstream=workstream
                )
                session.add(team)
                count += 1
                team_cache[workstream] = team_id
            else:
                team_cache[existing.workstream] = existing.id
        
        await session.commit()
        logger.info(f"Imported {count} teams")


async def import_sites(session: AsyncSession) -> None:
    """Import sites from CSV"""
    logger.info("Importing sites...")
    csv_path = CSV_BASE_PATH / CSV_FILES['sites']
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        
        for row in reader:
            site_id = safe_int(row.get('ID'))
            entity_id = safe_str(row.get('Entity ID'))
            site_name = safe_str(row.get('Site Name'))
            
            if not site_id:
                continue
            
            # Check if exists
            result = await session.execute(
                select(Site).where(Site.id == site_id)
            )
            existing = result.scalar_one_or_none()
            
            if not existing:
                site = Site(
                    id=site_id,
                    entity_id=entity_id,
                    site_name=site_name,
                    site=safe_str(row.get('Site')),
                    sector=safe_str(row.get('Sector')),
                    segment=safe_str(row.get('Segment')),
                    division=safe_str(row.get('Division')),
                    region=safe_str(row.get('Region')),
                    zone=safe_str(row.get('Zone')),
                    country=safe_str(row.get('Country')),
                    controller_name=safe_str(row.get('Controller Name')),
                    controller_email=safe_str(row.get('Controller Email'))
                )
                session.add(site)
                count += 1
                if entity_id:
                    site_cache[entity_id] = site_id
            else:
                if existing.entity_id:
                    site_cache[existing.entity_id] = existing.id
        
        await session.commit()
        logger.info(f"Imported {count} sites")


async def import_employees(session: AsyncSession) -> None:
    """Import employees from CSV"""
    logger.info("Importing employees...")
    csv_path = CSV_BASE_PATH / CSV_FILES['employees']
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        
        for row in reader:
            emp_id = safe_int(row.get('ID'))
            emp_number = safe_str(row.get('Title'))
            emp_name = safe_str(row.get('Employee Name'))
            emp_email = safe_str(row.get('Employee Email'))
            
            if not emp_id or not emp_number:
                continue
            
            # Check if exists
            result = await session.execute(
                select(Employee).where(Employee.id == emp_id)
            )
            existing = result.scalar_one_or_none()
            
            if not existing:
                # Default password is "Password@123"
                employee = Employee(
                    id=emp_id,
                    employee_number=emp_number,
                    employee_name=emp_name or emp_number,
                    employee_email=emp_email or f"{emp_number}@eaton.com",
                    password_hash=get_password_hash("Password@123"),
                    user_type=safe_str(row.get('User Type')) or 'User',
                    location=safe_str(row.get('Employee Location')),
                    is_active=(safe_str(row.get('Employee Status')) == 'Active'),
                    role_id=safe_int(row.get('Role ID')),
                    team_id=1,  # Default to RTR team
                )
                session.add(employee)
                count += 1
                employee_cache[emp_number] = emp_id
            else:
                employee_cache[existing.employee_number] = existing.id
        
        await session.commit()
        logger.info(f"Imported {count} employees")


async def import_projects(session: AsyncSession) -> None:
    """Import projects from CSV"""
    logger.info("Importing projects...")
    csv_path = CSV_BASE_PATH / CSV_FILES['projects']
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        
        for row in reader:
            proj_id = safe_int(row.get('ID'))
            proj_name = safe_str(row.get('Project Name'))
            
            if not proj_id or not proj_name:
                continue
            
            # Check if exists
            result = await session.execute(
                select(Project).where(Project.id == proj_id)
            )
            existing = result.scalar_one_or_none()
            
            if not existing:
                project = Project(
                    id=proj_id,
                    project_name=proj_name,
                    project_manager=safe_str(row.get('Project Manager')),
                    project_manager_id=safe_int(row.get('Project Manager ID')),
                    transition_manager=safe_str(row.get('Transition Manager')),
                    transition_manager_id=safe_int(row.get('Transition Manager ID')),
                    start_date=parse_date(row.get('Start Date')),
                    end_date=parse_date(row.get('End Date')),
                    project_location=safe_str(row.get('Project Location'))
                )
                session.add(project)
                count += 1
                project_cache[proj_name] = proj_id
            else:
                project_cache[existing.project_name] = existing.id
        
        await session.commit()
        logger.info(f"Imported {count} projects")


async def import_controls(session: AsyncSession) -> None:
    """Import controls from CSV"""
    logger.info("Importing controls...")
    csv_path = CSV_BASE_PATH / CSV_FILES['controls']
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        
        for row in reader:
            ctrl_id = safe_int(row.get('ID'))
            ctrl_name = safe_str(row.get('Control Name'))
            
            if not ctrl_id or not ctrl_name:
                continue
            
            # Check if exists
            result = await session.execute(
                select(Control).where(Control.id == ctrl_id)
            )
            existing = result.scalar_one_or_none()
            
            if not existing:
                control = Control(
                    id=ctrl_id,
                    control_name=ctrl_name,
                    process=safe_str(row.get('Process')),
                    control_description=safe_str(row.get('Control Description')),
                    frequency=safe_str(row.get('Frequency')),
                    north_star_ownership=safe_str(row.get('North Star Ownership')),
                    arcs_related=safe_str(row.get('ARCS Related'))
                )
                session.add(control)
                count += 1
                control_cache[ctrl_name] = ctrl_id
            else:
                control_cache[existing.control_name] = existing.id
        
        await session.commit()
        logger.info(f"Imported {count} controls")


async def import_activities(session: AsyncSession) -> None:
    """Import activities from CSV"""
    logger.info("Importing activities... (this may take a while)")
    csv_path = CSV_BASE_PATH / CSV_FILES['activities']
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        batch_size = 500
        batch = []
        
        for row in reader:
            activity_id = safe_int(row.get('ID'))
            title = safe_str(row.get('Title'))
            
            if not activity_id:
                continue
            
            # Build activity object
            activity = ActivityCentralRepository(
                id=activity_id,
                title=title,
                region=safe_str(row.get('Region')),
                activity_location=safe_str(row.get('Activity Location')),
                site_id=safe_int(row.get('Site ID')),
                site=safe_str(row.get('Site')),
                segment=safe_str(row.get('Segment')),
                process_level_2=safe_str(row.get('Process (Level 2)')),
                sub_process_level_3=safe_str(row.get('Sub Process (Level 3)')),
                activity_details_level_4=safe_str(row.get('Activity Details (Level 4)')),
                activity_type=safe_str(row.get('Activity Type')),
                fin_statement_category=safe_str(row.get('Fin Statement Category')),
                normalized_activity_name=safe_str(row.get('Normalized Activity Name')),
                purpose=safe_str(row.get('Purpose')),
                system_application=safe_str(row.get('System Application')),
                frequency=safe_str(row.get('Frequency')),
                work_day_kpi=safe_str(row.get('Work Day KPI')),
                time_kpi=safe_str(row.get('Time KPI')),
                week=safe_str(row.get('Week')),
                total_estimated_time_minutes=safe_float(row.get('Total Estimated Time in Minutes as per volume')),
                est_time_hours=safe_float(row.get('Est Time in hr as per frequency ')),
                employee_id=safe_int(row.get('Employee ID')),
                activity_current_owner=safe_str(row.get('Activity Current Owner')),
                crm_id=safe_str(row.get('CRM ID')),
                crm_name=safe_str(row.get('CRM Name')),
                responsible_id=safe_str(row.get('Responsible ID ')),
                responsible_name=safe_str(row.get('Responsible Name')),
                activity_current_team_owner=safe_str(row.get('Activity Current Team Owner')),
                north_star=safe_str(row.get('North Star')),
                activity_status=safe_str(row.get('Activity Status')),
                in_transition_scope=(safe_str(row.get('In Transition Scope')) == 'Yes'),
                in_optimization_scope=(safe_str(row.get('In Optimization Scope')) == 'Yes'),
                in_month_end_checklist_scope=(safe_str(row.get('In Month End Check List Scope')) == 'Yes'),
                control_id=safe_int(row.get('Control ID')),
                sop_link=safe_str(row.get('SOP Link')),
                gfa_fsc=safe_str(row.get('GFA FSC')),
                sop=safe_str(row.get('SOP')),
                created_date=parse_date(row.get('Created')),
                created_by=safe_str(row.get('Created By')),
                modified_date=parse_date(row.get('Modified')),
                modified_by=safe_str(row.get('Modified By'))
            )
            
            batch.append(activity)
            count += 1
            
            # Commit in batches
            if len(batch) >= batch_size:
                session.add_all(batch)
                await session.commit()
                logger.info(f"Imported {count} activities so far...")
                batch = []
        
        # Commit remaining
        if batch:
            session.add_all(batch)
            await session.commit()
        
        logger.info(f"Imported {count} activities total")


async def import_issues(session: AsyncSession) -> None:
    """Import issues from CSV"""
    logger.info("Importing issues...")
    csv_path = CSV_BASE_PATH / CSV_FILES['issues']
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        batch_size = 200
        batch = []
        
        for row in reader:
            issue_id = safe_int(row.get('ID'))
            
            if not issue_id:
                continue
            
            issue = IssueLog(
                id=issue_id,
                central_repository_id=safe_int(row.get('Central Repository ID')),
                activity_details=safe_str(row.get('Activity Details (Level 4)')),
                project_name=safe_str(row.get('Project Name')),
                site=safe_str(row.get('Site')),
                segment=safe_str(row.get('Segment')),
                region=safe_str(row.get('Region')),
                requestor=safe_str(row.get('Requestor')),
                trainer_id=safe_int(row.get('Trainer ID')),
                trainer_name=safe_str(row.get('Trainer Name')),
                trainee_id=safe_int(row.get('Trainee ID')),
                trainee_name=safe_str(row.get('Trainee Name')),
                activity_phase=safe_str(row.get('Activity Phase')),
                issue_type=safe_str(row.get('Issue Type')),
                issue_description=safe_str(row.get('Issue Description')),
                severity=safe_str(row.get('Severity')),
                project_manager_id=safe_int(row.get('Project Manager ID')),
                project_manager_name=safe_str(row.get('Project Manager Name')),
                transition_manager_id=safe_int(row.get('Transition Manager ID')),
                transition_manager_name=safe_str(row.get('Transition Manager Name')),
                pm_tm_comments=safe_str(row.get('PM TM Comments')),
                resolution_owner_id=safe_int(row.get('Resolution Owner ID')),
                resolution_owner=safe_str(row.get('Resolution Owner')),
                resolution_owner_comments=safe_str(row.get('Resolution Owner Comments')),
                issue_status=safe_str(row.get('Issue Status')),
                created_date=parse_date(row.get('Created'))
            )
            
            batch.append(issue)
            count += 1
            
            # Commit in batches
            if len(batch) >= batch_size:
                session.add_all(batch)
                await session.commit()
                logger.info(f"Imported {count} issues so far...")
                batch = []
        
        # Commit remaining
        if batch:
            session.add_all(batch)
            await session.commit()
        
        logger.info(f"Imported {count} issues total")


async def main():
    """Main import function"""
    logger.info("Starting data import...")
    logger.info(f"CSV base path: {CSV_BASE_PATH}")
    
    # Initialize database
    await init_db()
    
    # Get database session
    async with get_db_session() as session:
        try:
            # Import in order to respect foreign key constraints
            await import_roles(session)
            await import_teams(session)
            await import_sites(session)
            await import_employees(session)
            await import_projects(session)
            await import_controls(session)
            await import_activities(session)
            await import_issues(session)
            
            logger.info("✓ Data import completed successfully!")
            
            # Print summary
            logger.info("\n" + "="*50)
            logger.info("IMPORT SUMMARY")
            logger.info("="*50)
            logger.info(f"Roles: {len(role_cache)}")
            logger.info(f"Teams: {len(team_cache)}")
            logger.info(f"Sites: {len(site_cache)}")
            logger.info(f"Employees: {len(employee_cache)}")
            logger.info(f"Projects: {len(project_cache)}")
            logger.info(f"Controls: {len(control_cache)}")
            logger.info("="*50)
            
        except Exception as e:
            logger.error(f"Error during import: {str(e)}", exc_info=True)
            await session.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(main())
