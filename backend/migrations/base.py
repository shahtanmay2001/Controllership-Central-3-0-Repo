"""
Base Migration Utilities

Common functions and classes for data migration scripts.
"""
import csv
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MigrationBase:
    """Base class for data migration"""
    
    def __init__(self, db_url: str, csv_base_path: str):
        """
        Initialize migration base
        
        Args:
            db_url: Database connection URL
            csv_base_path: Base path where CSV files are located
        """
        self.db_url = db_url
        self.csv_base_path = Path(csv_base_path)
        self.engine = create_engine(db_url, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
    def get_session(self) -> Session:
        """Get database session"""
        return self.SessionLocal()
    
    def read_csv(self, filename: str) -> List[Dict[str, Any]]:
        """
        Read CSV file and return list of dictionaries
        
        Args:
            filename: CSV filename relative to csv_base_path
            
        Returns:
            List of dictionaries with CSV data
        """
        filepath = self.csv_base_path / filename
        
        if not filepath.exists():
            logger.error(f"CSV file not found: {filepath}")
            return []
        
        try:
            with open(filepath, 'r', encoding='utf-8-sig') as csvfile:
                reader = csv.DictReader(csvfile)
                data = list(reader)
                logger.info(f"Read {len(data)} rows from {filename}")
                return data
        except Exception as e:
            logger.error(f"Failed to read CSV {filename}: {e}")
            return []
    
    def clean_string(self, value: Any) -> Optional[str]:
        """
        Clean and normalize string value
        
        Args:
            value: Value to clean
            
        Returns:
            Cleaned string or None
        """
        if value is None or value == '':
            return None
        
        # Convert to string and strip whitespace
        cleaned = str(value).strip()
        
        # Return None for empty strings
        if cleaned == '' or cleaned.lower() in ['none', 'null', 'n/a', '-']:
            return None
        
        return cleaned
    
    def parse_boolean(self, value: Any) -> bool:
        """
        Parse boolean value from various formats
        
        Args:
            value: Value to parse
            
        Returns:
            Boolean value
        """
        if isinstance(value, bool):
            return value
        
        if value is None or value == '':
            return False
        
        str_value = str(value).strip().lower()
        return str_value in ['true', 'yes', '1', 'y', 'checked', 'on']
    
    def parse_date(self, value: Any) -> Optional[datetime]:
        """
        Parse date from various formats
        
        Args:
            value: Date value to parse
            
        Returns:
            Datetime object or None
        """
        if value is None or value == '':
            return None
        
        # Common date formats
        formats = [
            '%Y-%m-%d',
            '%m/%d/%Y',
            '%d/%m/%Y',
            '%Y-%m-%d %H:%M:%S',
            '%m/%d/%Y %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%S.%f',
        ]
        
        str_value = str(value).strip()
        
        for fmt in formats:
            try:
                return datetime.strptime(str_value, fmt)
            except ValueError:
                continue
        
        logger.warning(f"Could not parse date: {value}")
        return None
    
    def parse_int(self, value: Any) -> Optional[int]:
        """
        Parse integer value
        
        Args:
            value: Value to parse
            
        Returns:
            Integer or None
        """
        if value is None or value == '':
            return None
        
        try:
            return int(float(str(value)))
        except (ValueError, TypeError):
            return None
    
    def parse_float(self, value: Any) -> Optional[float]:
        """
        Parse float value
        
        Args:
            value: Value to parse
            
        Returns:
            Float or None
        """
        if value is None or value == '':
            return None
        
        try:
            return float(str(value))
        except (ValueError, TypeError):
            return None
    
    def batch_insert(self, session: Session, objects: List[Any], 
                    batch_size: int = 1000) -> int:
        """
        Insert objects in batches
        
        Args:
            session: Database session
            objects: List of SQLAlchemy model objects
            batch_size: Number of objects per batch
            
        Returns:
            Number of objects inserted
        """
        total_inserted = 0
        
        for i in range(0, len(objects), batch_size):
            batch = objects[i:i + batch_size]
            try:
                session.add_all(batch)
                session.commit()
                total_inserted += len(batch)
                logger.info(f"Inserted batch {i//batch_size + 1}: {len(batch)} records")
            except SQLAlchemyError as e:
                session.rollback()
                logger.error(f"Failed to insert batch {i//batch_size + 1}: {e}")
                
                # Try inserting one by one
                for obj in batch:
                    try:
                        session.add(obj)
                        session.commit()
                        total_inserted += 1
                    except SQLAlchemyError as e:
                        session.rollback()
                        logger.error(f"Failed to insert record: {e}")
        
        return total_inserted
    
    def clear_table(self, session: Session, table_name: str):
        """
        Clear all data from a table
        
        Args:
            session: Database session
            table_name: Name of table to clear
        """
        try:
            session.execute(text(f"DELETE FROM {table_name}"))
            session.commit()
            logger.info(f"Cleared table: {table_name}")
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to clear table {table_name}: {e}")
    
    def get_or_create(self, session: Session, model, **kwargs):
        """
        Get existing object or create new one
        
        Args:
            session: Database session
            model: SQLAlchemy model class
            **kwargs: Filter/creation parameters
            
        Returns:
            Tuple of (object, created_flag)
        """
        instance = session.query(model).filter_by(**kwargs).first()
        if instance:
            return instance, False
        else:
            instance = model(**kwargs)
            session.add(instance)
            return instance, True


class MigrationReport:
    """Track and report migration statistics"""
    
    def __init__(self):
        self.stats = {}
    
    def add(self, table: str, inserted: int, updated: int = 0, 
            skipped: int = 0, errors: int = 0):
        """Add statistics for a table"""
        self.stats[table] = {
            'inserted': inserted,
            'updated': updated,
            'skipped': skipped,
            'errors': errors,
            'total': inserted + updated + skipped + errors
        }
    
    def print_report(self):
        """Print migration report"""
        print("\n" + "="*80)
        print("MIGRATION REPORT")
        print("="*80)
        
        total_inserted = 0
        total_updated = 0
        total_skipped = 0
        total_errors = 0
        
        for table, stats in self.stats.items():
            print(f"\n{table}:")
            print(f"  Inserted: {stats['inserted']}")
            print(f"  Updated:  {stats['updated']}")
            print(f"  Skipped:  {stats['skipped']}")
            print(f"  Errors:   {stats['errors']}")
            print(f"  Total:    {stats['total']}")
            
            total_inserted += stats['inserted']
            total_updated += stats['updated']
            total_skipped += stats['skipped']
            total_errors += stats['errors']
        
        print("\n" + "-"*80)
        print(f"TOTALS:")
        print(f"  Inserted: {total_inserted}")
        print(f"  Updated:  {total_updated}")
        print(f"  Skipped:  {total_skipped}")
        print(f"  Errors:   {total_errors}")
        print(f"  Total:    {total_inserted + total_updated + total_skipped + total_errors}")
        print("="*80 + "\n")
