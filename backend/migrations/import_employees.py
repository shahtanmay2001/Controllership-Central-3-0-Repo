"""
Employee Data Import

Import employee data from CSV file to database.
Creates user accounts with hashed passwords.
"""
from typing import Dict
from sqlalchemy.exc import SQLAlchemyError
from app.models.employee import Employee
from app.core.security import get_password_hash
from migrations.base import MigrationBase, logger


class EmployeeMigration(MigrationBase):
    """Handle employee data migration"""
    
    def import_employees(self, clear_existing: bool = False) -> Dict:
        """
        Import employees from CSV
        
        Args:
            clear_existing: Whether to clear existing data
            
        Returns:
            Dictionary with import statistics
        """
        session = self.get_session()
        stats = {'inserted': 0, 'errors': 0, 'skipped': 0}
        
        try:
            # Clear existing data if requested
            if clear_existing:
                self.clear_table(session, 'employees')
            
            # Read CSV data
            csv_data = self.read_csv('Employee (1).csv')
            
            if not csv_data:
                logger.warning("No employee data found in CSV")
                return stats
            
            employees = []
            email_set = set()
            
            for idx, row in enumerate(csv_data, 1):
                try:
                    # Extract and clean data
                    email = self.clean_string(row.get('Email'))
                    name = self.clean_string(row.get('Name'))
                    role = self.clean_string(row.get('Role'))
                    team = self.clean_string(row.get('Team'))
                    site = self.clean_string(row.get('Site'))
                    manager_email = self.clean_string(row.get('Manager Email'))
                    is_active = self.parse_boolean(row.get('Active', 'true'))
                    is_admin = self.parse_boolean(row.get('Admin', 'false'))
                    
                    # Validate required fields
                    if not email:
                        logger.warning(f"Row {idx}: Missing email, skipping")
                        stats['skipped'] += 1
                        continue
                    
                    # Skip duplicates in CSV
                    if email in email_set:
                        logger.warning(f"Row {idx}: Duplicate email {email}, skipping")
                        stats['skipped'] += 1
                        continue
                    
                    email_set.add(email)
                    
                    # Default password: "Eaton@2024" (to be changed on first login)
                    # In production, should send password reset email
                    default_password = "Eaton@2024"
                    hashed_password = get_password_hash(default_password)
                    
                    # Create employee object
                    employee = Employee(
                        email=email,
                        name=name or email.split('@')[0],  # Use email prefix if name missing
                        hashed_password=hashed_password,
                        role=role,
                        team=team,
                        site=site,
                        manager_email=manager_email,
                        is_active=is_active,
                        is_admin=is_admin
                    )
                    
                    employees.append(employee)
                    
                except Exception as e:
                    logger.error(f"Row {idx}: Failed to process - {e}")
                    stats['errors'] += 1
                    continue
            
            # Batch insert employees
            if employees:
                stats['inserted'] = self.batch_insert(session, employees, batch_size=500)
                logger.info(f"Successfully inserted {stats['inserted']} employees")
            
            # Create default admin if not exists
            self._create_default_admin(session)
            
        except Exception as e:
            logger.error(f"Employee migration failed: {e}", exc_info=True)
            stats['errors'] += 1
        finally:
            session.close()
        
        return stats
    
    def _create_default_admin(self, session):
        """Create default admin user if not exists"""
        try:
            admin_email = "admin@eaton.com"
            existing_admin = session.query(Employee).filter_by(email=admin_email).first()
            
            if not existing_admin:
                admin = Employee(
                    email=admin_email,
                    name="System Administrator",
                    hashed_password=get_password_hash("Admin@2024"),
                    role="System Admin",
                    team="IT",
                    is_active=True,
                    is_admin=True
                )
                session.add(admin)
                session.commit()
                logger.info(f"Created default admin user: {admin_email}")
            else:
                logger.info(f"Admin user already exists: {admin_email}")
                
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to create default admin: {e}")


def run_migration(csv_path: str, db_url: str, clear_existing: bool = False) -> Dict:
    """
    Run employee migration
    
    Args:
        csv_path: Path to CSV files directory
        db_url: Database connection URL
        clear_existing: Whether to clear existing data
        
    Returns:
        Dictionary with migration statistics
    """
    migration = EmployeeMigration(db_url, csv_path)
    return migration.import_employees(clear_existing)


if __name__ == '__main__':
    # For testing
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    from app.core.config import settings
    
    # Convert async URL to sync
    db_url = settings.DATABASE_URL.replace('+asyncpg', '').replace('+aiomysql', '')
    csv_path = Path(__file__).parent.parent.parent.parent
    
    stats = run_migration(str(csv_path), db_url, clear_existing=False)
    print(f"\nMigration completed:")
    print(f"  Inserted: {stats['inserted']}")
    print(f"  Errors: {stats['errors']}")
    print(f"  Skipped: {stats['skipped']}")
