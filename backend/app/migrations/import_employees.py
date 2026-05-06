"""
Import employees and create user accounts
"""
import logging
from sqlalchemy.orm import Session
from typing import Dict

from app.models.employee import Employee
from app.core.security import get_password_hash
from .import_utils import (
    read_csv_file, ImportProgress, clean_string, normalize_email,
    generate_username, generate_password, get_or_create, safe_bool
)

logger = logging.getLogger(__name__)


def import_employees(
    session: Session,
    csv_path: str,
    site_map: Dict[str, int],
    team_map: Dict[str, int],
    role_map: Dict[str, int]
) -> Dict[str, int]:
    """
    Import employees from CSV
    
    Args:
        session: Database session
        csv_path: Path to Employee CSV file
        site_map: Site name to ID mapping
        team_map: Team name to ID mapping
        role_map: Role name to ID mapping
        
    Returns:
        Dictionary mapping employee name to ID
    """
    logger.info("Importing employees...")
    
    rows = read_csv_file(csv_path)
    progress = ImportProgress(len(rows), "Employees")
    
    employee_map = {}
    email_map = {}
    passwords = []  # Store for password report
    
    for idx, row in enumerate(rows, 1):
        try:
            # Extract employee data
            full_name = clean_string(row.get('Full Name') or row.get('Title'))
            email = normalize_email(row.get('Email') or row.get('Work Email'))
            
            if not full_name:
                progress.add_error(idx, "Missing employee name")
                continue
            
            if not email:
                progress.add_error(idx, f"Missing email for {full_name}")
                continue
            
            # Check for duplicates
            if email in email_map:
                logger.warning(f"Duplicate email {email}, skipping row {idx}")
                continue
            
            # Get foreign keys
            site_name = clean_string(row.get('Site'))
            team_name = clean_string(row.get('Team'))
            role_name = clean_string(row.get('Role'))
            
            site_id = site_map.get(site_name) if site_name else None
            team_id = team_map.get(team_name) if team_name else None
            role_id = role_map.get(role_name) if role_name else None
            
            # Generate password for new users
            password = generate_password()
            password_hash = get_password_hash(password)
            
            # Create employee data
            employee_data = {
                'full_name': full_name,
                'email': email,
                'username': generate_username(full_name, email),
                'password_hash': password_hash,
                'site_id': site_id,
                'team_id': team_id,
                'role_id': role_id,
                'manager_name': clean_string(row.get('Manager')),
                'department': clean_string(row.get('Department')),
                'employee_id': clean_string(row.get('Employee ID')),
                'is_active': safe_bool(row.get('Is Active'), default=True),
                'is_admin': safe_bool(row.get('Is Admin'), default=False)
            }
            
            employee, created = get_or_create(
                session,
                Employee,
                defaults=employee_data,
                email=email
            )
            
            if not created:
                # Update existing employee
                for key, value in employee_data.items():
                    if value and key not in ['email', 'password_hash']:
                        setattr(employee, key, value)
            
            employee_map[full_name] = employee.id
            email_map[email] = employee.id
            
            if created:
                passwords.append({
                    'name': full_name,
                    'email': email,
                    'username': employee_data['username'],
                    'password': password
                })
            
            progress.update()
            
        except Exception as e:
            progress.add_error(idx, str(e))
    
    session.commit()
    progress.complete()
    
    # Save password report
    if passwords:
        save_password_report(passwords, 'employee_passwords.txt')
    
    return employee_map


def save_password_report(passwords: list, filename: str):
    """Save generated passwords to file for distribution"""
    from pathlib import Path
    
    output_path = Path(filename)
    
    with open(output_path, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("EMPLOYEE ACCOUNT CREDENTIALS\n")
        f.write("=" * 80 + "\n\n")
        f.write("IMPORTANT: Distribute these credentials securely to each employee.\n")
        f.write("Users should change their password upon first login.\n\n")
        f.write("=" * 80 + "\n\n")
        
        for emp in passwords:
            f.write(f"Name: {emp['name']}\n")
            f.write(f"Email: {emp['email']}\n")
            f.write(f"Username: {emp['username']}\n")
            f.write(f"Password: {emp['password']}\n")
            f.write("-" * 80 + "\n\n")
    
    logger.info(f"Password report saved to {output_path}")
    logger.info(f"Generated passwords for {len(passwords)} new employees")


def create_admin_user(session: Session, email: str, password: str, full_name: str = "System Admin"):
    """
    Create or update admin user
    
    Args:
        session: Database session
        email: Admin email
        password: Admin password
        full_name: Admin full name
    """
    logger.info(f"Creating admin user: {email}")
    
    password_hash = get_password_hash(password)
    
    employee_data = {
        'full_name': full_name,
        'email': email,
        'username': generate_username(full_name, email),
        'password_hash': password_hash,
        'is_active': True,
        'is_admin': True
    }
    
    employee, created = get_or_create(
        session,
        Employee,
        defaults=employee_data,
        email=email
    )
    
    if not created:
        # Update existing user to admin
        employee.password_hash = password_hash
        employee.is_admin = True
        employee.is_active = True
    
    session.commit()
    
    action = "created" if created else "updated"
    logger.info(f"Admin user {action}: {email}")
    
    return employee
