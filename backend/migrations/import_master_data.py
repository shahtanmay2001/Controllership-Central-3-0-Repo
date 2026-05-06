"""
Master Data Import

Import master data (Projects, Controls, Teams, Roles) from CSV files to database.
"""
from typing import Dict
from app.models.master_data import Project, Control, Team, Role
from migrations.base import MigrationBase, logger


class MasterDataMigration(MigrationBase):
    """Handle master data migration"""
    
    def import_projects(self, clear_existing: bool = False) -> Dict:
        """Import projects from CSV"""
        session = self.get_session()
        stats = {'inserted': 0, 'errors': 0, 'skipped': 0}
        
        try:
            if clear_existing:
                self.clear_table(session, 'projects')
            
            csv_data = self.read_csv('Projects.csv')
            
            if not csv_data:
                logger.warning("No project data found")
                return stats
            
            projects = []
            project_names = set()
            
            for idx, row in enumerate(csv_data, 1):
                try:
                    project_name = self.clean_string(row.get('Project Name'))
                    description = self.clean_string(row.get('Description'))
                    project_owner = self.clean_string(row.get('Project Owner'))
                    is_active = self.parse_boolean(row.get('Active', 'true'))
                    
                    if not project_name or project_name in project_names:
                        stats['skipped'] += 1
                        continue
                    
                    project_names.add(project_name)
                    
                    project = Project(
                        project_name=project_name,
                        description=description,
                        project_owner=project_owner,
                        is_active=is_active
                    )
                    projects.append(project)
                    
                except Exception as e:
                    logger.error(f"Row {idx}: {e}")
                    stats['errors'] += 1
            
            if projects:
                stats['inserted'] = self.batch_insert(session, projects)
                logger.info(f"Inserted {stats['inserted']} projects")
                
        except Exception as e:
            logger.error(f"Project migration failed: {e}")
            stats['errors'] += 1
        finally:
            session.close()
        
        return stats
    
    def import_controls(self, clear_existing: bool = False) -> Dict:
        """Import controls from CSV"""
        session = self.get_session()
        stats = {'inserted': 0, 'errors': 0, 'skipped': 0}
        
        try:
            if clear_existing:
                self.clear_table(session, 'controls')
            
            csv_data = self.read_csv('Controls.csv')
            
            if not csv_data:
                logger.warning("No control data found")
                return stats
            
            controls = []
            control_ids = set()
            
            for idx, row in enumerate(csv_data, 1):
                try:
                    control_id = self.clean_string(row.get('Control ID'))
                    control_name = self.clean_string(row.get('Control Name'))
                    control_type = self.clean_string(row.get('Control Type'))
                    description = self.clean_string(row.get('Description'))
                    is_active = self.parse_boolean(row.get('Active', 'true'))
                    
                    if not control_id or control_id in control_ids:
                        stats['skipped'] += 1
                        continue
                    
                    control_ids.add(control_id)
                    
                    control = Control(
                        control_id=control_id,
                        control_name=control_name or control_id,
                        control_type=control_type,
                        description=description,
                        is_active=is_active
                    )
                    controls.append(control)
                    
                except Exception as e:
                    logger.error(f"Row {idx}: {e}")
                    stats['errors'] += 1
            
            if controls:
                stats['inserted'] = self.batch_insert(session, controls)
                logger.info(f"Inserted {stats['inserted']} controls")
                
        except Exception as e:
            logger.error(f"Control migration failed: {e}")
            stats['errors'] += 1
        finally:
            session.close()
        
        return stats
    
    def import_teams(self, clear_existing: bool = False) -> Dict:
        """Import teams from CSV"""
        session = self.get_session()
        stats = {'inserted': 0, 'errors': 0, 'skipped': 0}
        
        try:
            if clear_existing:
                self.clear_table(session, 'teams')
            
            csv_data = self.read_csv('Teams.csv')
            
            if not csv_data:
                logger.warning("No team data found")
                return stats
            
            teams = []
            team_names = set()
            
            for idx, row in enumerate(csv_data, 1):
                try:
                    team_name = self.clean_string(row.get('Team Name'))
                    description = self.clean_string(row.get('Description'))
                    team_lead_email = self.clean_string(row.get('Team Lead Email'))
                    
                    if not team_name or team_name in team_names:
                        stats['skipped'] += 1
                        continue
                    
                    team_names.add(team_name)
                    
                    team = Team(
                        team_name=team_name,
                        description=description,
                        team_lead_email=team_lead_email
                    )
                    teams.append(team)
                    
                except Exception as e:
                    logger.error(f"Row {idx}: {e}")
                    stats['errors'] += 1
            
            if teams:
                stats['inserted'] = self.batch_insert(session, teams)
                logger.info(f"Inserted {stats['inserted']} teams")
                
        except Exception as e:
            logger.error(f"Team migration failed: {e}")
            stats['errors'] += 1
        finally:
            session.close()
        
        return stats
    
    def import_roles(self, clear_existing: bool = False) -> Dict:
        """Import roles from CSV"""
        session = self.get_session()
        stats = {'inserted': 0, 'errors': 0, 'skipped': 0}
        
        try:
            if clear_existing:
                self.clear_table(session, 'roles')
            
            csv_data = self.read_csv('Role.csv')
            
            if not csv_data:
                logger.warning("No role data found")
                return stats
            
            roles = []
            role_names = set()
            
            for idx, row in enumerate(csv_data, 1):
                try:
                    role_name = self.clean_string(row.get('Role Name'))
                    description = self.clean_string(row.get('Description'))
                    
                    if not role_name or role_name in role_names:
                        stats['skipped'] += 1
                        continue
                    
                    role_names.add(role_name)
                    
                    role = Role(
                        role_name=role_name,
                        description=description
                    )
                    roles.append(role)
                    
                except Exception as e:
                    logger.error(f"Row {idx}: {e}")
                    stats['errors'] += 1
            
            if roles:
                stats['inserted'] = self.batch_insert(session, roles)
                logger.info(f"Inserted {stats['inserted']} roles")
                
        except Exception as e:
            logger.error(f"Role migration failed: {e}")
            stats['errors'] += 1
        finally:
            session.close()
        
        return stats


def run_migration(csv_path: str, db_url: str, clear_existing: bool = False) -> Dict:
    """
    Run master data migration
    
    Args:
        csv_path: Path to CSV files directory
        db_url: Database connection URL
        clear_existing: Whether to clear existing data
        
    Returns:
        Dictionary with migration statistics for all tables
    """
    migration = MasterDataMigration(db_url, csv_path)
    
    return {
        'projects': migration.import_projects(clear_existing),
        'controls': migration.import_controls(clear_existing),
        'teams': migration.import_teams(clear_existing),
        'roles': migration.import_roles(clear_existing)
    }
