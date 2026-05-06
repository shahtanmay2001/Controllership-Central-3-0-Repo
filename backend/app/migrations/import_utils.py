"""
Utility functions for data migration
"""
import csv
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class ImportProgress:
    """Track import progress"""
    
    def __init__(self, total: int, description: str):
        self.total = total
        self.current = 0
        self.description = description
        self.start_time = datetime.now()
        self.errors = []
    
    def update(self, increment: int = 1):
        """Update progress"""
        self.current += increment
        if self.current % 100 == 0 or self.current == self.total:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            rate = self.current / elapsed if elapsed > 0 else 0
            remaining = (self.total - self.current) / rate if rate > 0 else 0
            logger.info(
                f"{self.description}: {self.current}/{self.total} "
                f"({self.current/self.total*100:.1f}%) - "
                f"Rate: {rate:.1f}/sec - ETA: {remaining:.0f}s"
            )
    
    def add_error(self, row_num: int, error: str):
        """Add an error"""
        self.errors.append({"row": row_num, "error": error})
        logger.error(f"Row {row_num}: {error}")
    
    def complete(self):
        """Mark as complete"""
        elapsed = (datetime.now() - self.start_time).total_seconds()
        logger.info(
            f"{self.description} complete: {self.current}/{self.total} imported "
            f"in {elapsed:.1f}s ({len(self.errors)} errors)"
        )


def read_csv_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Read CSV file and return list of dictionaries
    
    Args:
        file_path: Path to CSV file
        
    Returns:
        List of dictionaries with CSV data
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")
    
    rows = []
    with open(path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Remove BOM and strip whitespace from keys and values
            cleaned_row = {
                key.strip().replace('\ufeff', ''): value.strip() if value else None
                for key, value in row.items()
            }
            rows.append(cleaned_row)
    
    logger.info(f"Read {len(rows)} rows from {file_path}")
    return rows


def safe_int(value: Any, default: Optional[int] = None) -> Optional[int]:
    """Safely convert value to integer"""
    if value is None or value == '':
        return default
    try:
        return int(float(value))  # Handle both int and float strings
    except (ValueError, TypeError):
        return default


def safe_float(value: Any, default: Optional[float] = None) -> Optional[float]:
    """Safely convert value to float"""
    if value is None or value == '':
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def safe_bool(value: Any, default: bool = False) -> bool:
    """Safely convert value to boolean"""
    if value is None or value == '':
        return default
    
    if isinstance(value, bool):
        return value
    
    value_str = str(value).lower().strip()
    return value_str in ('true', 'yes', '1', 'y', 't')


def safe_date(value: Any) -> Optional[datetime]:
    """Safely convert value to datetime"""
    if value is None or value == '':
        return None
    
    # Try common date formats
    formats = [
        '%Y-%m-%d',
        '%m/%d/%Y',
        '%d/%m/%Y',
        '%Y-%m-%d %H:%M:%S',
        '%m/%d/%Y %H:%M:%S',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%dT%H:%M:%S.%f',
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(str(value), fmt)
        except ValueError:
            continue
    
    logger.warning(f"Could not parse date: {value}")
    return None


def clean_string(value: Any, max_length: Optional[int] = None) -> Optional[str]:
    """Clean and truncate string"""
    if value is None or value == '':
        return None
    
    cleaned = str(value).strip()
    if max_length and len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
        logger.warning(f"Truncated string to {max_length} characters")
    
    return cleaned if cleaned else None


def normalize_email(email: Any) -> Optional[str]:
    """Normalize email address"""
    if email is None or email == '':
        return None
    
    email_str = str(email).strip().lower()
    
    # Basic email validation
    if '@' not in email_str or '.' not in email_str:
        logger.warning(f"Invalid email format: {email_str}")
        return None
    
    return email_str


def generate_username(full_name: str, email: str) -> str:
    """Generate username from name or email"""
    if email:
        return email.split('@')[0]
    
    # Use first part of name
    return full_name.lower().replace(' ', '.') if full_name else 'user'


def generate_password() -> str:
    """Generate random password for new users"""
    import secrets
    import string
    
    # Generate 12-character password with letters, digits, and symbols
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(secrets.choice(alphabet) for _ in range(12))
    
    return password


def batch_insert(session, model_class, records: List[Dict], batch_size: int = 1000):
    """
    Insert records in batches for better performance
    
    Args:
        session: Database session
        model_class: SQLAlchemy model class
        records: List of dictionaries with record data
        batch_size: Number of records per batch
    """
    total = len(records)
    inserted = 0
    
    for i in range(0, total, batch_size):
        batch = records[i:i + batch_size]
        objects = [model_class(**record) for record in batch]
        session.add_all(objects)
        session.flush()
        inserted += len(batch)
        logger.info(f"Inserted batch: {inserted}/{total}")
    
    session.commit()
    logger.info(f"Batch insert complete: {inserted} records")


def get_or_create(session, model_class, defaults: Dict = None, **kwargs):
    """
    Get existing record or create new one
    
    Args:
        session: Database session
        model_class: SQLAlchemy model class
        defaults: Default values for new record
        **kwargs: Filter criteria
        
    Returns:
        Tuple of (instance, created)
    """
    instance = session.query(model_class).filter_by(**kwargs).first()
    
    if instance:
        return instance, False
    
    params = dict(kwargs)
    if defaults:
        params.update(defaults)
    
    instance = model_class(**params)
    session.add(instance)
    session.flush()
    
    return instance, True


def validate_required_fields(row: Dict, required_fields: List[str], row_num: int) -> bool:
    """
    Validate that required fields are present
    
    Args:
        row: Data row
        required_fields: List of required field names
        row_num: Row number for error reporting
        
    Returns:
        True if valid, False otherwise
    """
    missing = [field for field in required_fields if not row.get(field)]
    
    if missing:
        logger.error(f"Row {row_num}: Missing required fields: {missing}")
        return False
    
    return True


def build_lookup_map(session, model_class, key_field: str, value_field: str = 'id') -> Dict:
    """
    Build lookup map for foreign key references
    
    Args:
        session: Database session
        model_class: SQLAlchemy model class
        key_field: Field to use as key
        value_field: Field to use as value (default: id)
        
    Returns:
        Dictionary mapping keys to values
    """
    query = session.query(
        getattr(model_class, key_field),
        getattr(model_class, value_field)
    )
    
    lookup = {key: value for key, value in query.all()}
    logger.info(f"Built lookup map for {model_class.__name__}: {len(lookup)} entries")
    
    return lookup
