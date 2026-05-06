"""
Main data migration script
Orchestrates import of all CSV files into database
"""
import logging
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.core.database import get_sync_session
from app.core.config import settings

from import_master_data import import_all_master_data
from import_employees import import_employees, create_admin_user
from import_activities import import_activities

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'migration_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def run_migration(data_dir: str):
    """
    Run complete data migration
    
    Args:
        data_dir: Directory containing CSV files
    """
    start_time = datetime.now()
    logger.info("=" * 80)
    logger.info("STARTING DATA MIGRATION")
    logger.info("=" * 80)
    logger.info(f"Data directory: {data_dir}")
    logger.info(f"Start time: {start_time}")
    logger.info("")
    
    # Get database session
    session = next(get_sync_session())
    
    try:
        # Phase 1: Import master data (roles, teams, sites, projects, controls)
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 1: MASTER DATA")
        logger.info("=" * 80)
        lookups = import_all_master_data(session, data_dir)
        
        # Phase 2: Import employees
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 2: EMPLOYEES")
        logger.info("=" * 80)
        
        employee_csv = Path(data_dir) / "Employee (1).csv"
        if not employee_csv.exists():
            employee_csv = Path(data_dir) / "Employee.csv"
        
        if employee_csv.exists():
            employee_map = import_employees(
                session,
                str(employee_csv),
                lookups.get('sites', {}),
                lookups.get('teams', {}),
                lookups.get('roles', {})
            )
            logger.info(f"Employees imported: {len(employee_map)}")
        else:
            logger.warning("Employee CSV not found, skipping")
            employee_map = {}
        
        # Create admin user
        logger.info("\nCreating admin user...")
        create_admin_user(
            session,
            email="admin@eaton.com",
            password="Admin@123",  # Change this!
            full_name="System Administrator"
        )
        
        # Phase 3: Import activities
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 3: ACTIVITIES CENTRAL REPOSITORY")
        logger.info("=" * 80)
        
        activities_csv = Path(data_dir) / "Activities Central Repository.csv"
        if activities_csv.exists():
            activity_map = import_activities(
                session,
                str(activities_csv),
                lookups.get('sites', {}),
                employee_map
            )
            logger.info(f"Activities imported: {len(activity_map)}")
        else:
            logger.warning("Activities CSV not found, skipping")
            activity_map = {}
        
        # Summary
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.info("\n" + "=" * 80)
        logger.info("MIGRATION COMPLETE")
        logger.info("=" * 80)
        logger.info(f"Total time: {elapsed:.1f} seconds")
        logger.info(f"Roles: {len(lookups.get('roles', {}))}")
        logger.info(f"Teams: {len(lookups.get('teams', {}))}")
        logger.info(f"Sites: {len(lookups.get('sites', {}))}")
        logger.info(f"Projects: {len(lookups.get('projects', {}))}")
        logger.info(f"Controls: {len(lookups.get('controls', {}))}")
        logger.info(f"Employees: {len(employee_map)}")
        logger.info(f"Activities: {len(activity_map)}")
        logger.info("\nNOTE: Check employee_passwords.txt for user credentials")
        logger.info("      Default admin: admin@eaton.com / Admin@123")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"Migration failed: {str(e)}", exc_info=True)
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Migrate CSV data to database")
    parser.add_argument(
        "data_dir",
        help="Directory containing CSV files"
    )
    
    args = parser.parse_args()
    
    # Validate directory
    data_path = Path(args.data_dir)
    if not data_path.exists():
        logger.error(f"Data directory not found: {args.data_dir}")
        sys.exit(1)
    
    # Run migration
    run_migration(args.data_dir)
