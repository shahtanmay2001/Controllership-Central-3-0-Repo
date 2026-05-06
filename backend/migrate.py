"""
Data Migration Script

Main script to orchestrate data migration from CSV files to database.
Imports data in the correct order to respect foreign key constraints.

Usage:
    python -m backend.migrate --csv-path "path/to/csv/files" --db-url "postgresql://..."
    
    Or use environment variables:
    python -m backend.migrate
"""
import argparse
import sys
import os
from pathlib import Path

# Add backend directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.config import settings
from migrations.base import MigrationReport, logger
from migrations import (
    import_employees,
    import_sites,
    import_master_data,
    import_activities,
    import_work_transitions,
    import_issues,
    import_supporting
)


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Migrate CSV data to database')
    parser.add_argument(
        '--csv-path',
        type=str,
        default=None,
        help='Path to directory containing CSV files'
    )
    parser.add_argument(
        '--db-url',
        type=str,
        default=None,
        help='Database connection URL'
    )
    parser.add_argument(
        '--clear-tables',
        action='store_true',
        help='Clear existing data before import (WARNING: destructive)'
    )
    parser.add_argument(
        '--skip-employees',
        action='store_true',
        help='Skip employee import'
    )
    parser.add_argument(
        '--skip-sites',
        action='store_true',
        help='Skip sites import'
    )
    parser.add_argument(
        '--skip-master-data',
        action='store_true',
        help='Skip master data import (projects, controls, teams, roles)'
    )
    parser.add_argument(
        '--skip-activities',
        action='store_true',
        help='Skip activities import'
    )
    parser.add_argument(
        '--skip-transitions',
        action='store_true',
        help='Skip work transitions import'
    )
    parser.add_argument(
        '--skip-issues',
        action='store_true',
        help='Skip issues import'
    )
    parser.add_argument(
        '--skip-supporting',
        action='store_true',
        help='Skip supporting tables import'
    )
    
    return parser.parse_args()


def main():
    """Main migration function"""
    args = parse_arguments()
    
    # Determine CSV path
    csv_path = args.csv_path or os.getenv('CSV_DATA_PATH', '../../')
    csv_path = Path(csv_path).resolve()
    
    # Determine database URL
    # Convert async URL to sync for migration
    db_url = args.db_url or settings.DATABASE_URL
    db_url = db_url.replace('+asyncpg', '').replace('+aiomysql', '')
    
    logger.info("="*80)
    logger.info("CONTROLLERSHIP CENTRAL - DATA MIGRATION")
    logger.info("="*80)
    logger.info(f"CSV Path: {csv_path}")
    logger.info(f"Database: {db_url.split('@')[-1]}")  # Hide credentials
    logger.info(f"Clear tables: {args.clear_tables}")
    logger.info("="*80)
    
    if not csv_path.exists():
        logger.error(f"CSV path does not exist: {csv_path}")
        sys.exit(1)
    
    # Confirm if clearing tables
    if args.clear_tables:
        response = input("\n⚠️  WARNING: This will DELETE all existing data! Continue? (yes/no): ")
        if response.lower() != 'yes':
            logger.info("Migration cancelled by user")
            sys.exit(0)
    
    # Initialize migration report
    report = MigrationReport()
    
    try:
        # Step 1: Import Employees
        if not args.skip_employees:
            logger.info("\n" + "="*80)
            logger.info("STEP 1: Importing Employees")
            logger.info("="*80)
            stats = import_employees.run_migration(
                csv_path=str(csv_path),
                db_url=db_url,
                clear_existing=args.clear_tables
            )
            report.add('employees', stats['inserted'], stats.get('errors', 0))
        
        # Step 2: Import Sites
        if not args.skip_sites:
            logger.info("\n" + "="*80)
            logger.info("STEP 2: Importing Sites")
            logger.info("="*80)
            stats = import_sites.run_migration(
                csv_path=str(csv_path),
                db_url=db_url,
                clear_existing=args.clear_tables
            )
            report.add('sites', stats['inserted'], stats.get('errors', 0))
        
        # Step 3: Import Master Data (Projects, Controls, Teams, Roles)
        if not args.skip_master_data:
            logger.info("\n" + "="*80)
            logger.info("STEP 3: Importing Master Data")
            logger.info("="*80)
            stats = import_master_data.run_migration(
                csv_path=str(csv_path),
                db_url=db_url,
                clear_existing=args.clear_tables
            )
            for table, table_stats in stats.items():
                report.add(table, table_stats['inserted'], table_stats.get('errors', 0))
        
        # Step 4: Import Activities
        if not args.skip_activities:
            logger.info("\n" + "="*80)
            logger.info("STEP 4: Importing Activities")
            logger.info("="*80)
            stats = import_activities.run_migration(
                csv_path=str(csv_path),
                db_url=db_url,
                clear_existing=args.clear_tables
            )
            report.add('activities', stats['inserted'], stats.get('errors', 0))
        
        # Step 5: Import Work Transitions
        if not args.skip_transitions:
            logger.info("\n" + "="*80)
            logger.info("STEP 5: Importing Work Transitions")
            logger.info("="*80)
            stats = import_work_transitions.run_migration(
                csv_path=str(csv_path),
                db_url=db_url,
                clear_existing=args.clear_tables
            )
            report.add('work_transitions', stats['inserted'], stats.get('errors', 0))
        
        # Step 6: Import Issues and Notes
        if not args.skip_issues:
            logger.info("\n" + "="*80)
            logger.info("STEP 6: Importing Issues and Notes")
            logger.info("="*80)
            stats = import_issues.run_migration(
                csv_path=str(csv_path),
                db_url=db_url,
                clear_existing=args.clear_tables
            )
            for table, table_stats in stats.items():
                report.add(table, table_stats['inserted'], table_stats.get('errors', 0))
        
        # Step 7: Import Supporting Tables
        if not args.skip_supporting:
            logger.info("\n" + "="*80)
            logger.info("STEP 7: Importing Supporting Tables")
            logger.info("="*80)
            stats = import_supporting.run_migration(
                csv_path=str(csv_path),
                db_url=db_url,
                clear_existing=args.clear_tables
            )
            for table, table_stats in stats.items():
                report.add(table, table_stats['inserted'], table_stats.get('errors', 0))
        
        # Print final report
        report.print_report()
        
        logger.info("✅ Migration completed successfully!")
        
    except KeyboardInterrupt:
        logger.warning("\n⚠️  Migration cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n❌ Migration failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
