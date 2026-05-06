"""
Import master data: Sites, Projects, Controls, Teams, Roles
"""
import logging
from sqlalchemy.orm import Session
from typing import Dict

from app.models.site import Site
from app.models.master_data import Project, Control, Team, Role
from .import_utils import (
    read_csv_file, ImportProgress, safe_int, clean_string,
    get_or_create, validate_required_fields
)

logger = logging.getLogger(__name__)


def import_roles(session: Session, csv_path: str) -> Dict[str, int]:
    """Import roles from CSV"""
    logger.info("Importing roles...")
    
    rows = read_csv_file(csv_path)
    progress = ImportProgress(len(rows), "Roles")
    
    role_map = {}
    
    for idx, row in enumerate(rows, 1):
        try:
            role_name = clean_string(row.get('Role') or row.get('Title'))
            
            if not role_name:
                progress.add_error(idx, "Missing role name")
                continue
            
            role, created = get_or_create(
                session,
                Role,
                name=role_name
            )
            
            role_map[role_name] = role.id
            progress.update()
            
        except Exception as e:
            progress.add_error(idx, str(e))
    
    session.commit()
    progress.complete()
    
    return role_map


def import_teams(session: Session, csv_path: str) -> Dict[str, int]:
    """Import teams from CSV"""
    logger.info("Importing teams...")
    
    rows = read_csv_file(csv_path)
    progress = ImportProgress(len(rows), "Teams")
    
    team_map = {}
    
    for idx, row in enumerate(rows, 1):
        try:
            team_name = clean_string(row.get('Team') or row.get('Title'))
            description = clean_string(row.get('Description'))
            
            if not team_name:
                progress.add_error(idx, "Missing team name")
                continue
            
            team, created = get_or_create(
                session,
                Team,
                defaults={'description': description},
                name=team_name
            )
            
            if not created and description:
                team.description = description
            
            team_map[team_name] = team.id
            progress.update()
            
        except Exception as e:
            progress.add_error(idx, str(e))
    
    session.commit()
    progress.complete()
    
    return team_map


def import_sites(session: Session, csv_path: str) -> Dict[str, int]:
    """Import sites from CSV"""
    logger.info("Importing sites...")
    
    rows = read_csv_file(csv_path)
    progress = ImportProgress(len(rows), "Sites")
    
    site_map = {}
    
    for idx, row in enumerate(rows, 1):
        try:
            site_name = clean_string(row.get('Site') or row.get('Title'))
            
            if not site_name:
                progress.add_error(idx, "Missing site name")
                continue
            
            site_data = {
                'site_name': site_name,
                'region': clean_string(row.get('Region')),
                'country': clean_string(row.get('Country')),
                'segment': clean_string(row.get('Segment')),
                'is_active': True
            }
            
            site, created = get_or_create(
                session,
                Site,
                defaults=site_data,
                site_name=site_name
            )
            
            if not created:
                # Update existing site
                for key, value in site_data.items():
                    if value and key != 'site_name':
                        setattr(site, key, value)
            
            site_map[site_name] = site.id
            progress.update()
            
        except Exception as e:
            progress.add_error(idx, str(e))
    
    session.commit()
    progress.complete()
    
    return site_map


def import_projects(session: Session, csv_path: str) -> Dict[str, int]:
    """Import projects from CSV"""
    logger.info("Importing projects...")
    
    rows = read_csv_file(csv_path)
    progress = ImportProgress(len(rows), "Projects")
    
    project_map = {}
    
    for idx, row in enumerate(rows, 1):
        try:
            project_name = clean_string(row.get('Project') or row.get('Title'))
            
            if not project_name:
                progress.add_error(idx, "Missing project name")
                continue
            
            project_data = {
                'project_name': project_name,
                'description': clean_string(row.get('Description')),
                'is_active': True
            }
            
            project, created = get_or_create(
                session,
                Project,
                defaults=project_data,
                project_name=project_name
            )
            
            if not created and project_data['description']:
                project.description = project_data['description']
            
            project_map[project_name] = project.id
            progress.update()
            
        except Exception as e:
            progress.add_error(idx, str(e))
    
    session.commit()
    progress.complete()
    
    return project_map


def import_controls(session: Session, csv_path: str) -> Dict[str, int]:
    """Import controls from CSV"""
    logger.info("Importing controls...")
    
    rows = read_csv_file(csv_path)
    progress = ImportProgress(len(rows), "Controls")
    
    control_map = {}
    
    for idx, row in enumerate(rows, 1):
        try:
            control_name = clean_string(row.get('Control') or row.get('Title'))
            
            if not control_name:
                progress.add_error(idx, "Missing control name")
                continue
            
            control_data = {
                'control_name': control_name,
                'description': clean_string(row.get('Description')),
                'control_type': clean_string(row.get('Control Type')),
                'is_active': True
            }
            
            control, created = get_or_create(
                session,
                Control,
                defaults=control_data,
                control_name=control_name
            )
            
            if not created:
                if control_data['description']:
                    control.description = control_data['description']
                if control_data['control_type']:
                    control.control_type = control_data['control_type']
            
            control_map[control_name] = control.id
            progress.update()
            
        except Exception as e:
            progress.add_error(idx, str(e))
    
    session.commit()
    progress.complete()
    
    return control_map


def import_all_master_data(session: Session, data_dir: str) -> Dict[str, Dict[str, int]]:
    """
    Import all master data tables
    
    Args:
        session: Database session
        data_dir: Directory containing CSV files
        
    Returns:
        Dictionary of lookup maps
    """
    from pathlib import Path
    
    base_path = Path(data_dir)
    
    lookups = {}
    
    # Import in dependency order
    role_file = base_path / "Role.csv"
    if role_file.exists():
        lookups['roles'] = import_roles(session, str(role_file))
    
    team_file = base_path / "Teams.csv"
    if team_file.exists():
        lookups['teams'] = import_teams(session, str(team_file))
    
    site_file = base_path / "Sites.csv"
    if site_file.exists():
        lookups['sites'] = import_sites(session, str(site_file))
    
    project_file = base_path / "Projects.csv"
    if project_file.exists():
        lookups['projects'] = import_projects(session, str(project_file))
    
    control_file = base_path / "Controls.csv"
    if control_file.exists():
        lookups['controls'] = import_controls(session, str(control_file))
    
    logger.info("Master data import complete")
    logger.info(f"  Roles: {len(lookups.get('roles', {}))}")
    logger.info(f"  Teams: {len(lookups.get('teams', {}))}")
    logger.info(f"  Sites: {len(lookups.get('sites', {}))}")
    logger.info(f"  Projects: {len(lookups.get('projects', {}))}")
    logger.info(f"  Controls: {len(lookups.get('controls', {}))}")
    
    return lookups
