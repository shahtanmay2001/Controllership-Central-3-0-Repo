"""
Controllership Central - CSV Data Import Script
Imports all CSV data from the CC Extract folder into the SQLite database.
Maps SharePoint list columns to SQLAlchemy model columns.
"""
import csv
import sqlite3
import os
import sys
import json
from datetime import datetime, date

# ---- Configuration ----
CSV_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DB_PATH = os.path.join(os.path.dirname(__file__), 'backend', 'controllership_central.db')

def parse_date(val):
    """Parse various date formats from SharePoint CSVs."""
    if not val or val.strip() == '':
        return None
    val = val.strip()
    for fmt in (
        '%m/%d/%Y %I:%M:%S %p',
        '%m/%d/%Y %H:%M:%S',
        '%m/%d/%Y %I:%M %p',
        '%m/%d/%Y',
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d',
        '%d/%m/%Y',
        '%m-%d-%Y',
    ):
        try:
            return datetime.strptime(val, fmt).strftime('%Y-%m-%d %H:%M:%S')
        except ValueError:
            continue
    return None

def safe_int(val):
    if not val or val.strip() == '':
        return None
    try:
        return int(float(val.strip().replace(',', '')))
    except (ValueError, TypeError):
        return None

def safe_float(val):
    if not val or val.strip() == '':
        return None
    try:
        return float(val.strip().replace(',', ''))
    except (ValueError, TypeError):
        return None

def safe_str(val, max_len=None):
    if val is None:
        return None
    val = val.strip()
    if val == '':
        return None
    if max_len:
        val = val[:max_len]
    return val

def safe_bool(val):
    if not val or val.strip() == '':
        return 0
    v = val.strip().lower()
    return 1 if v in ('yes', 'true', '1', 'y') else 0

def read_csv(filename):
    """Read CSV file and return list of dicts."""
    path = os.path.join(CSV_ROOT, filename)
    if not os.path.exists(path):
        print(f"  WARNING: File not found: {filename}")
        return []
    rows = []
    with open(path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def import_roles(conn):
    """Import Role.csv -> roles table"""
    print("\n--- Importing Roles ---")
    rows = read_csv('Role.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO roles (id, role_name, is_active)
                VALUES (?, ?, 1)
            """, (
                safe_int(row.get('ID')),
                safe_str(row.get('Role Title'), 100),
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting role {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} roles")


def import_teams(conn):
    """Import Teams.csv -> teams table"""
    print("\n--- Importing Teams ---")
    rows = read_csv('Teams.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO teams (id, team_name, is_active)
                VALUES (?, ?, 1)
            """, (
                safe_int(row.get('ID')),
                safe_str(row.get('Workstream'), 100),
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting team {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} teams")


def import_employees(conn):
    """Import Employee (1).csv -> employees table"""
    print("\n--- Importing Employees ---")
    rows = read_csv('Employee (1).csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            emp_id = safe_int(row.get('ID'))
            emp_name = safe_str(row.get('Employee Name'), 200) or 'Unknown'
            emp_email = safe_str(row.get('Employee Email'), 200)
            user_type = safe_str(row.get('User Type'), 50)
            location = safe_str(row.get('Employee Location'), 100)
            status = safe_str(row.get('Employee Status'), 50)
            role_id = safe_int(row.get('Role ID'))
            
            # Generate employee number from ID or title
            title = safe_str(row.get('Title'), 50) or f"EMP{emp_id:05d}"
            
            is_active = 1
            if status and status.lower() in ('inactive', 'disabled', 'removed'):
                is_active = 0
            
            if not emp_email:
                emp_email = f"employee{emp_id}@eaton.com"
            
            cursor.execute("""
                INSERT OR REPLACE INTO employees 
                (id, employee_number, employee_name, employee_email, user_type, role_id, location, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                emp_id, title, emp_name, emp_email, user_type, role_id, location, is_active
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting employee {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} employees")


def import_sites(conn):
    """Import Sites.csv -> sites table"""
    print("\n--- Importing Sites ---")
    rows = read_csv('Sites.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            site_id = safe_int(row.get('ID'))
            entity_id = safe_str(row.get('Entity ID'), 50)
            site_name = safe_str(row.get('Site Name'), 200) or safe_str(row.get('Site'), 200) or 'Unknown'
            site_code = safe_str(row.get('Site'), 50) or entity_id or f"SITE{site_id:05d}"
            region = safe_str(row.get('Region'), 50)
            segment = safe_str(row.get('Segment'), 50)
            controller_email = safe_str(row.get('Controller Email'), 200)
            
            # Use Sector/Division/Zone as location info
            location_parts = [safe_str(row.get('Sector')), safe_str(row.get('Division')), safe_str(row.get('Zone'))]
            location = ' / '.join([p for p in location_parts if p]) or safe_str(row.get('Country'), 100)
            
            cursor.execute("""
                INSERT OR REPLACE INTO sites 
                (id, site_code, site_name, region, location, segment, site_controller_email, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """, (
                site_id, site_code, site_name, region, 
                safe_str(location, 100) if location else None,
                segment, controller_email
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting site {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} sites")


def import_projects(conn):
    """Import Projects.csv -> projects table"""
    print("\n--- Importing Projects ---")
    rows = read_csv('Projects.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            proj_id = safe_int(row.get('ID'))
            proj_name = safe_str(row.get('Project Name'), 200) or 'Unknown'
            proj_code = f"PRJ{proj_id:05d}"
            pm_email = safe_str(row.get('Project Manager'), 200)
            pm_id = safe_str(row.get('Project Manager ID'), 200)
            tm = safe_str(row.get('Transition Manager'), 200)
            tm_id = safe_str(row.get('Transition Manager ID'), 200)
            start_date = parse_date(row.get('Start Date'))
            end_date = parse_date(row.get('End Date'))
            location = safe_str(row.get('Project Location'), 200)
            
            description = f"PM: {pm_email or pm_id or 'N/A'}, TM: {tm or tm_id or 'N/A'}, Location: {location or 'N/A'}"
            
            cursor.execute("""
                INSERT OR REPLACE INTO projects 
                (id, project_code, project_name, project_description, project_manager_email, 
                 start_date, target_end_date, status, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'Active', 1)
            """, (
                proj_id, proj_code, proj_name, description, pm_email,
                start_date, end_date
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting project {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} projects")


def import_controls(conn):
    """Import Controls.csv -> controls table"""
    print("\n--- Importing Controls ---")
    rows = read_csv('Controls.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            ctrl_id = safe_int(row.get('ID'))
            ctrl_name = safe_str(row.get('Control Name'), 200) or 'Unknown'
            ctrl_number = f"CTRL{ctrl_id:05d}"
            control_desc = safe_str(row.get('Control Description'))
            process = safe_str(row.get('Process'), 100)
            frequency = safe_str(row.get('Frequency'), 50)
            north_star = safe_str(row.get('North Star Ownership'), 200)
            arcs = safe_str(row.get('ARCS Related'), 50)
            
            ctrl_type = 'Preventive'  # default
            
            full_desc = f"Process: {process or 'N/A'}\nFrequency: {frequency or 'N/A'}\nNorth Star: {north_star or 'N/A'}\nARCS Related: {arcs or 'N/A'}"
            if control_desc:
                full_desc = control_desc + '\n' + full_desc
            
            cursor.execute("""
                INSERT OR REPLACE INTO controls 
                (id, control_number, control_name, control_description, control_type, 
                 control_category, frequency, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """, (
                ctrl_id, ctrl_number, ctrl_name, full_desc, ctrl_type,
                process, frequency
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting control {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} controls")


def import_activities(conn):
    """Import Activities Central Repository.csv -> activities_central_repository table"""
    print("\n--- Importing Activities Central Repository ---")
    rows = read_csv('Activities Central Repository.csv')
    if not rows:
        return
    
    cursor = conn.cursor()
    count = 0
    errors = 0
    batch = []
    
    for row in rows:
        try:
            act_id = safe_int(row.get('ID'))
            title = safe_str(row.get('Title'), 50) or f"ACT{act_id:05d}"
            
            # Map CSV columns to DB columns
            region = safe_str(row.get('Region'), 50)
            location = safe_str(row.get('Activity Location'), 100)
            site_id = safe_int(row.get('Site ID'))
            site_name = safe_str(row.get('Site'), 200)
            segment = safe_str(row.get('Segment'), 50)
            
            # Activity details
            process_l2 = safe_str(row.get('Process (Level 2)'), 200)
            subprocess_l3 = safe_str(row.get('Sub Process (Level 3)'), 500)
            activity_l4 = safe_str(row.get('Activity Details (Level 4)'), 500) or 'N/A'
            activity_type = safe_str(row.get('Activity Type'), 100) or 'General'
            fin_cat = safe_str(row.get('Fin Statement Category'), 100)
            normalized_name = safe_str(row.get('Normalized Activity Name'), 200)
            purpose = safe_str(row.get('Purpose'), 200)
            system_app = safe_str(row.get('System Application'), 200)
            
            # Timing
            frequency = safe_str(row.get('Frequency'), 50)
            workday_kpi = safe_str(row.get('Work Day KPI'), 50)
            time_kpi = safe_str(row.get('Time KPI'), 50)
            week = safe_str(row.get('Week'), 50)
            total_time_min = safe_int(row.get('Total Estimated Time in Minutes as per volume'))
            est_time_hr = safe_float(row.get('Est Time in hr as per frequency'))
            
            # Ownership
            employee_id = safe_int(row.get('Employee ID'))
            current_owner = safe_str(row.get('Activity Current Owner'), 200)
            crm_id = safe_str(row.get('CRM ID'), 200)
            crm_name = safe_str(row.get('CRM Name'), 200)
            responsible_id = safe_str(row.get('Responsible ID'), 200)
            responsible_name = safe_str(row.get('Responsible Name'), 200)
            team_owner = safe_str(row.get('Activity Current Team Owner'), 100)
            
            # Classification
            north_star = safe_str(row.get('North Star'), 50)
            activity_status = safe_str(row.get('Activity Status'), 50) or 'Active'
            in_transition = safe_bool(row.get('In Transition Scope'))
            in_optimization = safe_bool(row.get('In Optimization Scope'))
            in_mec = safe_bool(row.get('In Month End Check List Scope'))
            
            # SOX / Controls
            serial_no = safe_str(row.get('S.No.'), 50)
            control_id = safe_str(row.get('Control ID'), 50)
            sop_link = safe_str(row.get('SOP Link'), 500)
            gfa_fsc = safe_str(row.get('GFA FSC'), 200)
            sop = safe_str(row.get('SOP'), 200)
            
            # Metadata
            created = parse_date(row.get('Created'))
            created_by = safe_str(row.get('Created By'), 200) or 'System Import'
            modified = parse_date(row.get('Modified'))
            modified_by = safe_str(row.get('Modified By'), 200)
            
            # Build description from multi-column data
            desc_parts = []
            if normalized_name:
                desc_parts.append(f"Normalized: {normalized_name}")
            if purpose:
                desc_parts.append(f"Purpose: {purpose}")
            if system_app:
                desc_parts.append(f"System: {system_app}")
            if gfa_fsc:
                desc_parts.append(f"GFA FSC: {gfa_fsc}")
            if sop:
                desc_parts.append(f"SOP: {sop}")
            description = '\n'.join(desc_parts) if desc_parts else None

            # Determine is_critical based on control_id presence
            is_critical = 1 if control_id else 0
            requires_sox = 1 if control_id else 0
            
            # Map activity_type (CSV) to activity_type (DB)
            # CSV has: activity_type column
            # DB has: activity_type (not null), sub_activity, activity_description
            
            batch.append((
                act_id,               # id
                title,                # line_number (unique identifier)
                activity_type,        # activity_type
                subprocess_l3,        # sub_activity (Level 3)
                activity_l4,          # activity_description (Level 4 details) + extra info
                site_id,              # site_code (FK to sites.id)
                site_name,            # site_name
                region,               # region
                segment,              # segment
                current_owner,        # controller_name (mapped to current owner name)
                None,                 # controller_email
                frequency,            # frequency
                week,                 # month (re-using for week info)
                total_time_min,       # working_days_needed
                responsible_name,     # first_owner
                None,                 # first_owner_email
                crm_name,             # second_owner
                None,                 # second_owner_email
                activity_status,      # status
                north_star,           # current_phase (storing north_star classification)
                None,                 # phase_status
                None,                 # start_date
                None,                 # due_date
                None,                 # completion_date
                est_time_hr,          # estimated_hours
                None,                 # actual_hours
                None,                 # complexity_score
                is_critical,          # is_critical
                in_mec,               # is_month_end
                requires_sox,         # requires_sox
                0,                    # is_deleted
                created_by,           # created_by
                created,              # created_at
                modified_by,          # updated_by
                modified,             # updated_at
            ))
            count += 1
            
            # Batch insert every 5000 rows
            if len(batch) >= 5000:
                cursor.executemany("""
                    INSERT OR REPLACE INTO activities_central_repository 
                    (id, line_number, activity_type, sub_activity, activity_description,
                     site_code, site_name, region, segment, 
                     controller_name, controller_email,
                     frequency, month, working_days_needed,
                     first_owner, first_owner_email, second_owner, second_owner_email,
                     status, current_phase, phase_status,
                     start_date, due_date, completion_date,
                     estimated_hours, actual_hours, complexity_score,
                     is_critical, is_month_end, requires_sox, is_deleted,
                     created_by, created_at, updated_by, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, batch)
                conn.commit()
                print(f"  ... inserted {count} rows so far")
                batch = []
                
        except Exception as e:
            errors += 1
            if errors <= 5:
                print(f"  Error on row {row.get('ID')}: {e}")
    
    # Insert remaining rows
    if batch:
        cursor.executemany("""
            INSERT OR REPLACE INTO activities_central_repository 
            (id, line_number, activity_type, sub_activity, activity_description,
             site_code, site_name, region, segment, 
             controller_name, controller_email,
             frequency, month, working_days_needed,
             first_owner, first_owner_email, second_owner, second_owner_email,
             status, current_phase, phase_status,
             start_date, due_date, completion_date,
             estimated_hours, actual_hours, complexity_score,
             is_critical, is_month_end, requires_sox, is_deleted,
             created_by, created_at, updated_by, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, batch)
        conn.commit()
    
    print(f"  Imported {count} activities ({errors} errors)")


def import_issues(conn):
    """Import Issue Log.csv -> issue_log table"""
    print("\n--- Importing Issue Log ---")
    rows = read_csv('Issue Log.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            issue_id = safe_int(row.get('ID'))
            issue_number = f"ISS{issue_id:05d}"
            
            cr_id = safe_str(row.get('Central Repository ID'), 50)
            activity_detail = safe_str(row.get('Activity Details (Level 4)'), 500)
            project_name = safe_str(row.get('Project Name'), 200)
            site = safe_str(row.get('Site'), 50)
            segment = safe_str(row.get('Segment'), 50)
            region = safe_str(row.get('Region'), 50)
            requestor = safe_str(row.get('Requestor'), 200)
            
            trainer_id = safe_str(row.get('Trainer ID'), 200)
            trainer_name = safe_str(row.get('Trainer Name'), 200)
            trainee_id = safe_str(row.get('Trainee ID'), 200)
            trainee_name = safe_str(row.get('Trainee Name'), 200)
            
            activity_phase = safe_str(row.get('Activity Phase'), 50)
            issue_type = safe_str(row.get('Issue Type'), 100)
            issue_desc = safe_str(row.get('Issue Description')) or 'No description'
            severity = safe_str(row.get('Severity'), 50) or 'Medium'
            
            pm_id = safe_str(row.get('Project Manager ID'), 200)
            pm_name = safe_str(row.get('Project Manager Name'), 200)
            tm_id = safe_str(row.get('Transition Manager ID'), 200)
            tm_name = safe_str(row.get('Transition Manager Name'), 200)
            pm_tm_comments = safe_str(row.get('PM TM Comments'))
            
            resolution_owner_id = safe_str(row.get('Resolution Owner ID'), 200)
            resolution_owner = safe_str(row.get('Resolution Owner'), 200)
            resolution_comments = safe_str(row.get('Resolution Owner Comments'))
            issue_status = safe_str(row.get('Issue Status'), 50) or 'Open'
            created = parse_date(row.get('Created'))
            
            # Build full description with context
            desc_parts = [issue_desc]
            if activity_detail:
                desc_parts.append(f"Activity: {activity_detail}")
            if project_name:
                desc_parts.append(f"Project: {project_name}")
            if activity_phase:
                desc_parts.append(f"Phase: {activity_phase}")
            if trainer_name:
                desc_parts.append(f"Trainer: {trainer_name}")
            if trainee_name:
                desc_parts.append(f"Trainee: {trainee_name}")
            if pm_name:
                desc_parts.append(f"PM: {pm_name}")
            if tm_name:
                desc_parts.append(f"TM: {tm_name}")
            if pm_tm_comments:
                desc_parts.append(f"PM/TM Comments: {pm_tm_comments}")
            
            full_desc = '\n'.join(desc_parts)
            
            # Build title from available info
            issue_title = f"{issue_type or 'Issue'} - {site or 'Unknown Site'}"
            if activity_detail:
                issue_title = f"{issue_type or 'Issue'} - {activity_detail[:100]}"
            
            # Map severity
            priority = 'Normal'
            if severity and severity.lower() == 'high':
                priority = 'High'
            elif severity and severity.lower() == 'low':
                priority = 'Low'
            elif severity and severity.lower() == 'critical':
                priority = 'Critical'
            
            # Map status
            status_map = {
                'submitted': 'Open',
                'in progress': 'In Progress',
                'completed': 'Closed',
                'closed': 'Closed',
                'open': 'Open',
                'resolved': 'Closed',
            }
            mapped_status = status_map.get((issue_status or '').lower(), issue_status or 'Open')
            
            cursor.execute("""
                INSERT OR REPLACE INTO issue_log 
                (id, issue_number, issue_title, issue_description, issue_type,
                 priority, severity, affected_activity, affected_site, affected_process,
                 reported_by, reported_by_email, assigned_to, assigned_to_email,
                 status, resolution_description,
                 reported_date, created_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                issue_id, issue_number, issue_title[:300], full_desc, issue_type,
                priority, severity, cr_id, site, activity_phase,
                requestor or 'Unknown', None,
                resolution_owner, None,
                mapped_status, resolution_comments,
                created, requestor or 'System Import', created
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting issue {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} issues")


def import_activity_notes(conn):
    """Import Activity Notes.csv -> activity_notes table"""
    print("\n--- Importing Activity Notes ---")
    rows = read_csv('Activity Notes.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            note_id = safe_int(row.get('ID'))
            cr_id = safe_int(row.get('Central Repository ID'))
            note_title = safe_str(row.get('Note Title'), 200)
            note_desc = safe_str(row.get('Note Description')) or 'No content'
            note_type = safe_str(row.get('Note Type'), 50) or 'Comment'
            activity_phase = safe_str(row.get('Activity Phase'), 50)
            created_by = safe_str(row.get('Created By'), 200) or 'System'
            created = parse_date(row.get('Created'))
            
            content = note_desc
            if note_title:
                content = f"{note_title}\n{note_desc}"
            
            cursor.execute("""
                INSERT OR REPLACE INTO activity_notes 
                (id, activity_id, note_type, note_content, created_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                note_id, cr_id, note_type, content, created_by, created
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting note {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} activity notes")


def import_sprints(conn):
    """Import Sprint.csv -> sprints table"""
    print("\n--- Importing Sprints ---")
    rows = read_csv('Sprint.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            sprint_id = safe_int(row.get('ID'))
            sprint_name = safe_str(row.get('Sprint'), 100) or f'Sprint {sprint_id}'
            
            cursor.execute("""
                INSERT OR REPLACE INTO sprints 
                (id, sprint_name, status)
                VALUES (?, ?, 'Planned')
            """, (sprint_id, sprint_name))
            count += 1
        except Exception as e:
            print(f"  Error inserting sprint {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} sprints")


def import_templates(conn):
    """Import Templates Repository.csv -> templates table"""
    print("\n--- Importing Templates ---")
    rows = read_csv('Templates Repository.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            tmpl_id = safe_int(row.get('ID'))
            tmpl_name = safe_str(row.get('Template Name'), 200) or 'Unknown'
            category = safe_str(row.get('Category'), 100)
            req_type = safe_str(row.get('Type Of Request'), 50)
            description = safe_str(row.get('Description'))
            training = safe_str(row.get('Training Content'))
            module_val = safe_str(row.get('Module'), 100)
            
            desc_parts = []
            if description:
                desc_parts.append(description)
            if req_type:
                desc_parts.append(f"Type: {req_type}")
            if module_val:
                desc_parts.append(f"Module: {module_val}")
            if training:
                desc_parts.append(f"Training: {training}")
            
            full_desc = '\n'.join(desc_parts) if desc_parts else None
            
            # Training links
            training_link = safe_str(row.get('Training'), 500)
            
            cursor.execute("""
                INSERT OR REPLACE INTO templates 
                (id, template_name, template_description, template_type, 
                 file_path, category, is_active, created_by)
                VALUES (?, ?, ?, ?, ?, ?, 1, 'System Import')
            """, (
                tmpl_id, tmpl_name, full_desc, req_type,
                training_link, category
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting template {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} templates")


def import_useful_links(conn):
    """Import Solutions Useful Links.csv -> useful_links table"""
    print("\n--- Importing Useful Links ---")
    rows = read_csv('Solutions Useful Links.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for i, row in enumerate(rows, 1):
        try:
            link_title = safe_str(row.get('Solution Name'), 200) or 'Unknown'
            link_url = safe_str(row.get('Link to Access to Solution'), 500) or '#'
            
            cursor.execute("""
                INSERT OR REPLACE INTO useful_links 
                (id, link_title, link_url, category, is_active)
                VALUES (?, ?, ?, 'Solution', 1)
            """, (i, link_title, link_url))
            count += 1
        except Exception as e:
            print(f"  Error inserting link: {e}")
    conn.commit()
    print(f"  Imported {count} useful links")


def import_change_hub(conn):
    """Import Change Hub.csv -> change_hub table"""
    print("\n--- Importing Change Hub ---")
    rows = read_csv('Change Hub.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            ch_id = safe_int(row.get('ID'))
            requestor = safe_str(row.get('Requestor Name'), 200)
            req_email = safe_str(row.get('Requestor Email'), 200)
            req_type = safe_str(row.get('Type Of Request'), 50)
            created = parse_date(row.get('Created'))
            
            change_number = f"CHG{ch_id:05d}"
            change_title = f"{req_type or 'Change'} by {requestor or 'Unknown'}"
            
            cursor.execute("""
                INSERT OR REPLACE INTO change_hub 
                (id, change_number, change_title, change_type, 
                 requested_by, requested_by_email, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 'Submitted', ?)
            """, (
                ch_id, change_number, change_title, req_type,
                requestor, req_email, created
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting change hub {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} change hub entries")


def import_sop_approvers(conn):
    """Import SOP Approvers.csv -> sop_approvers table"""
    print("\n--- Importing SOP Approvers ---")
    rows = read_csv('SOP Approvers.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            sop_id = safe_int(row.get('ID'))
            name = safe_str(row.get('SOP Approver Name'), 200)
            email = safe_str(row.get('SOP Approver Email'), 200)
            
            if not name and not email:
                continue
                
            cursor.execute("""
                INSERT OR REPLACE INTO sop_approvers 
                (id, approver_name, approver_email, is_active)
                VALUES (?, ?, ?, 1)
            """, (sop_id, name or 'Unknown', email or ''))
            count += 1
        except Exception as e:
            print(f"  Error inserting SOP approver {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} SOP approvers")


def import_general_requests(conn):
    """Import General Request Tracker.csv -> general_requests table"""
    print("\n--- Importing General Requests ---")
    rows = read_csv('General Request Tracker.csv')
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            req_id = safe_int(row.get('ID'))
            req_number = f"GR{req_id:05d}"
            req_email = safe_str(row.get('Requestor Email'), 200) or 'unknown@eaton.com'
            req_type = safe_str(row.get('Request Type'), 100)
            req_comments = safe_str(row.get('Requestor Comments'))
            status = safe_str(row.get('Status'), 50) or 'New'
            comments = safe_str(row.get('Comments'))
            
            # Build title and description
            title = f"{req_type or 'Request'} - #{req_id}"
            desc_parts = []
            if req_comments:
                desc_parts.append(req_comments)
            if comments:
                desc_parts.append(f"Admin Comments: {comments}")
            
            # Add employee/site/project context
            emp_name = safe_str(row.get('Employee Name'), 200)
            site_name = safe_str(row.get('Site Name'), 200)
            proj_name = safe_str(row.get('Project Name'), 200)
            if emp_name:
                desc_parts.append(f"Employee: {emp_name}")
            if site_name:
                desc_parts.append(f"Site: {site_name}")
            if proj_name:
                desc_parts.append(f"Project: {proj_name}")
            
            description = '\n'.join(desc_parts) if desc_parts else 'No details provided'
            
            cursor.execute("""
                INSERT OR REPLACE INTO general_requests 
                (id, request_number, request_title, request_description, 
                 request_category, requested_by, requested_by_email, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                req_id, req_number, title[:300], description,
                req_type, req_email, req_email, status
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting general request {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} general requests")


def import_update_requests(conn, csv_file, table_name, category_prefix):
    """Import various Record Update Request CSVs -> respective update request tables"""
    print(f"\n--- Importing {csv_file} ---")
    rows = read_csv(csv_file)
    if not rows:
        return
    cursor = conn.cursor()
    count = 0
    for row in rows:
        try:
            req_id = safe_int(row.get('ID'))
            req_number = f"{category_prefix}{req_id:05d}"
            requestor_name = safe_str(row.get('Requestor Name'), 200) or 'Unknown'
            requestor_email = safe_str(row.get('Requestor Email'), 200) or 'unknown@eaton.com'
            category = safe_str(row.get('Category'), 100)
            req_type = safe_str(row.get('Type of Request'), 50) or 'Update'
            created = parse_date(row.get('Created'))
            
            reason = f"Category: {category or 'N/A'}, Type: {req_type}"
            
            cursor.execute(f"""
                INSERT OR REPLACE INTO {table_name} 
                (id, request_number, request_type, reason_for_change,
                 requested_by, requested_by_email, request_date, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending')
            """, (
                req_id, req_number, req_type, reason,
                requestor_name, requestor_email, created
            ))
            count += 1
        except Exception as e:
            print(f"  Error inserting {category_prefix} request {row.get('ID')}: {e}")
    conn.commit()
    print(f"  Imported {count} {category_prefix} update requests")


def import_mec_status(conn):
    """Import Month End Checklist Status.csv -> mec_status table"""
    print("\n--- Importing MEC Status ---")
    rows = read_csv('Month End Checklist Status.csv')
    cursor = conn.cursor()
    
    # Always ensure the single MEC status row exists
    cursor.execute("""
        INSERT OR REPLACE INTO mec_status (id, checklist_item_id, period, status)
        VALUES (1, NULL, 'Jan 2025', 'Not Started')
    """)
    
    if rows:
        for row in rows:
            action = safe_str(row.get('Action'), 300)
            status = safe_str(row.get('MEC Status'), 50)
            if action or status:
                print(f"  MEC row: Action={action}, Status={status}")
    
    conn.commit()
    print(f"  MEC status initialized")


def create_tables(conn):
    """Create all tables matching the SQLAlchemy models (support.py is the source of truth)."""
    print("\n=== Creating Database Tables ===")
    cursor = conn.cursor()
    
    # Drop all tables in reverse order (handles FK constraints)
    tables_to_drop = [
        'background_job_queue', 'user_sessions', 'audit_log',
        'general_requests', 'change_hub', 'useful_links', 'templates',
        'sprints', 'sop_approvers',
        'mec_status', 'month_end_checklist',
        'control_update_requests', 'project_update_requests',
        'site_update_requests', 'employee_update_requests',
        'wt_update_requests', 'cr_update_requests',
        'activity_notes', 'issue_log', 'work_transitions',
        'activities_central_repository',
        'controls', 'projects', 'employees', 'teams', 'roles', 'sites',
    ]
    
    for t in tables_to_drop:
        cursor.execute(f"DROP TABLE IF EXISTS {t}")
    
    conn.commit()
    
    # Create tables in order (dependencies first)
    
    # --- ROLES ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role_name VARCHAR(100) UNIQUE NOT NULL,
            role_description TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- TEAMS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_name VARCHAR(100) UNIQUE NOT NULL,
            team_description TEXT,
            team_lead_email VARCHAR(200),
            region VARCHAR(50),
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- EMPLOYEES ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_number VARCHAR(50) UNIQUE NOT NULL,
            employee_name VARCHAR(200) NOT NULL,
            employee_email VARCHAR(200) UNIQUE NOT NULL,
            user_type VARCHAR(50),
            role_id INTEGER REFERENCES roles(id),
            team_id INTEGER REFERENCES teams(id),
            location VARCHAR(100),
            manager_email VARCHAR(200),
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- SITES ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            site_code VARCHAR(50) UNIQUE NOT NULL,
            site_name VARCHAR(200) NOT NULL,
            region VARCHAR(50),
            location VARCHAR(100),
            segment VARCHAR(50),
            site_controller_email VARCHAR(200),
            tm_email VARCHAR(200),
            pm_email VARCHAR(200),
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- PROJECTS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_code VARCHAR(50) UNIQUE NOT NULL,
            project_name VARCHAR(200) NOT NULL,
            project_description TEXT,
            project_type VARCHAR(50),
            project_manager_email VARCHAR(200),
            sponsor_email VARCHAR(200),
            start_date DATE,
            target_end_date DATE,
            actual_end_date DATE,
            status VARCHAR(50) DEFAULT 'Active',
            budget NUMERIC(15,2),
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- CONTROLS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS controls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            control_number VARCHAR(50) UNIQUE NOT NULL,
            control_name VARCHAR(200) NOT NULL,
            control_description TEXT,
            control_type VARCHAR(50),
            control_category VARCHAR(100),
            frequency VARCHAR(50),
            control_owner_email VARCHAR(200),
            is_sox_control BOOLEAN DEFAULT 0,
            is_key_control BOOLEAN DEFAULT 0,
            status VARCHAR(50) DEFAULT 'Active',
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- ACTIVITIES CENTRAL REPOSITORY ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activities_central_repository (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            line_number VARCHAR(50) UNIQUE NOT NULL,
            activity_type VARCHAR(100) NOT NULL,
            sub_activity VARCHAR(200),
            activity_description TEXT,
            site_code VARCHAR(50),
            site_name VARCHAR(200),
            region VARCHAR(50),
            segment VARCHAR(50),
            controller_name VARCHAR(200),
            controller_email VARCHAR(200),
            frequency VARCHAR(50),
            month VARCHAR(20),
            working_days_needed INTEGER,
            first_owner VARCHAR(200),
            first_owner_email VARCHAR(200),
            second_owner VARCHAR(200),
            second_owner_email VARCHAR(200),
            status VARCHAR(50) DEFAULT 'Active',
            current_phase VARCHAR(50),
            phase_status VARCHAR(50),
            start_date DATE,
            due_date DATE,
            completion_date DATE,
            estimated_hours NUMERIC(10,2),
            actual_hours NUMERIC(10,2),
            complexity_score INTEGER,
            is_critical BOOLEAN DEFAULT 0,
            is_month_end BOOLEAN DEFAULT 0,
            requires_sox BOOLEAN DEFAULT 0,
            is_deleted BOOLEAN DEFAULT 0,
            created_by VARCHAR(200) NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_by VARCHAR(200),
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            deleted_at DATETIME,
            deleted_by VARCHAR(200)
        )
    """)
    
    # --- WORK TRANSITIONS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS work_transitions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            activity_id INTEGER REFERENCES activities_central_repository(id),
            line_number VARCHAR(50) NOT NULL,
            phase VARCHAR(100) NOT NULL,
            phase_status VARCHAR(50) DEFAULT 'Not Started',
            transition_type VARCHAR(50),
            from_owner VARCHAR(200),
            from_owner_email VARCHAR(200),
            to_owner VARCHAR(200),
            to_owner_email VARCHAR(200),
            site_code VARCHAR(50),
            site_name VARCHAR(200),
            region VARCHAR(50),
            planned_start_date DATE,
            actual_start_date DATE,
            planned_end_date DATE,
            actual_end_date DATE,
            completion_percentage INTEGER DEFAULT 0,
            days_in_phase INTEGER,
            phase_comments TEXT,
            blockers TEXT,
            next_steps TEXT,
            requires_approval BOOLEAN DEFAULT 0,
            approved_by VARCHAR(200),
            approved_at DATETIME,
            approval_comments TEXT,
            is_on_schedule BOOLEAN DEFAULT 1,
            is_escalated BOOLEAN DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            created_by VARCHAR(200) NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_by VARCHAR(200),
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- ISSUE LOG ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS issue_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            issue_number VARCHAR(50) UNIQUE NOT NULL,
            issue_title VARCHAR(300) NOT NULL,
            issue_description TEXT NOT NULL,
            issue_type VARCHAR(100),
            priority VARCHAR(50) DEFAULT 'Medium',
            severity VARCHAR(50),
            affected_activity VARCHAR(50),
            affected_site VARCHAR(50),
            affected_process VARCHAR(200),
            reported_by VARCHAR(200) NOT NULL,
            reported_by_email VARCHAR(200),
            assigned_to VARCHAR(200),
            assigned_to_email VARCHAR(200),
            status VARCHAR(50) DEFAULT 'Open',
            resolution_status VARCHAR(50),
            resolution_description TEXT,
            reported_date DATE NOT NULL,
            target_resolution_date DATE,
            actual_resolution_date DATE,
            closed_date DATE,
            business_impact TEXT,
            affected_users_count INTEGER,
            estimated_hours_lost INTEGER,
            root_cause TEXT,
            corrective_action TEXT,
            preventive_action TEXT,
            is_escalated BOOLEAN DEFAULT 0,
            is_recurring BOOLEAN DEFAULT 0,
            requires_sox_review BOOLEAN DEFAULT 0,
            created_by VARCHAR(200) NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_by VARCHAR(200),
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            resolved_by VARCHAR(200),
            resolved_at DATETIME
        )
    """)
    
    # --- ACTIVITY NOTES ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            activity_id INTEGER REFERENCES activities_central_repository(id),
            line_number VARCHAR(50),
            note_type VARCHAR(50),
            note_content TEXT NOT NULL,
            created_by VARCHAR(200) NOT NULL,
            created_by_email VARCHAR(200),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            is_internal BOOLEAN DEFAULT 0
        )
    """)
    
    # --- MONTH END CHECKLIST ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS month_end_checklist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            checklist_item VARCHAR(300) NOT NULL,
            item_description TEXT,
            item_category VARCHAR(100),
            sequence_number INTEGER,
            responsible_role VARCHAR(100),
            is_critical BOOLEAN DEFAULT 0,
            estimated_duration_minutes INTEGER,
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- MEC STATUS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mec_status (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            checklist_item_id INTEGER REFERENCES month_end_checklist(id),
            period VARCHAR(20) NOT NULL,
            site_code VARCHAR(50),
            status VARCHAR(50) DEFAULT 'Not Started',
            completed_by VARCHAR(200),
            completed_by_email VARCHAR(200),
            completed_at DATETIME,
            comments TEXT,
            actual_duration_minutes INTEGER,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- SOP APPROVERS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sop_approvers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            approver_name VARCHAR(200) NOT NULL,
            approver_email VARCHAR(200) NOT NULL,
            approval_type VARCHAR(100),
            region VARCHAR(50),
            is_primary BOOLEAN DEFAULT 1,
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- SPRINTS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sprints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sprint_name VARCHAR(100) NOT NULL,
            sprint_number INTEGER,
            start_date DATE,
            end_date DATE,
            sprint_goal TEXT,
            team_id INTEGER REFERENCES teams(id),
            status VARCHAR(50) DEFAULT 'Planned',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- TEMPLATES ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS templates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            template_name VARCHAR(200) NOT NULL,
            template_description TEXT,
            template_type VARCHAR(50),
            file_path VARCHAR(500),
            category VARCHAR(100),
            is_active BOOLEAN DEFAULT 1,
            created_by VARCHAR(200),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- USEFUL LINKS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS useful_links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            link_title VARCHAR(200) NOT NULL,
            link_url VARCHAR(500) NOT NULL,
            link_description TEXT,
            category VARCHAR(100),
            is_active BOOLEAN DEFAULT 1,
            created_by VARCHAR(200),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- CHANGE HUB ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS change_hub (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            change_number VARCHAR(50) UNIQUE NOT NULL,
            change_title VARCHAR(300) NOT NULL,
            change_description TEXT,
            change_type VARCHAR(50),
            impact_level VARCHAR(50),
            requested_by VARCHAR(200),
            requested_by_email VARCHAR(200),
            implementation_date DATE,
            status VARCHAR(50) DEFAULT 'Submitted',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- GENERAL REQUESTS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS general_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_number VARCHAR(50) UNIQUE NOT NULL,
            request_title VARCHAR(300) NOT NULL,
            request_description TEXT,
            request_category VARCHAR(100),
            priority VARCHAR(50) DEFAULT 'Normal',
            requested_by VARCHAR(200) NOT NULL,
            requested_by_email VARCHAR(200),
            assigned_to VARCHAR(200),
            assigned_to_email VARCHAR(200),
            status VARCHAR(50) DEFAULT 'New',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- CR UPDATE REQUESTS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cr_update_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_number VARCHAR(50) UNIQUE NOT NULL,
            request_type VARCHAR(50) NOT NULL,
            line_number VARCHAR(50),
            activity_id INTEGER,
            requested_changes JSON,
            reason_for_change TEXT NOT NULL,
            business_justification TEXT,
            requested_by VARCHAR(200) NOT NULL,
            requested_by_email VARCHAR(200) NOT NULL,
            request_date DATE NOT NULL,
            status VARCHAR(50) DEFAULT 'Pending',
            approver_email VARCHAR(200),
            approved_by VARCHAR(200),
            approved_at DATETIME,
            approval_comments TEXT,
            implemented_by VARCHAR(200),
            implemented_at DATETIME,
            implementation_notes TEXT,
            target_implementation_date DATE,
            actual_implementation_date DATE,
            priority VARCHAR(50) DEFAULT 'Normal',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- WT UPDATE REQUESTS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS wt_update_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_number VARCHAR(50) UNIQUE NOT NULL,
            request_type VARCHAR(50) NOT NULL,
            work_transition_id INTEGER REFERENCES work_transitions(id),
            line_number VARCHAR(50),
            requested_changes JSON,
            reason_for_change TEXT NOT NULL,
            requested_by VARCHAR(200) NOT NULL,
            requested_by_email VARCHAR(200) NOT NULL,
            request_date DATE NOT NULL,
            status VARCHAR(50) DEFAULT 'Pending',
            approver_email VARCHAR(200),
            approved_by VARCHAR(200),
            approved_at DATETIME,
            approval_comments TEXT,
            priority VARCHAR(50) DEFAULT 'Normal',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- EMPLOYEE UPDATE REQUESTS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employee_update_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_number VARCHAR(50) UNIQUE NOT NULL,
            request_type VARCHAR(50) NOT NULL,
            employee_id INTEGER REFERENCES employees(id),
            employee_number VARCHAR(50),
            requested_changes JSON,
            reason_for_change TEXT NOT NULL,
            requested_by VARCHAR(200) NOT NULL,
            requested_by_email VARCHAR(200) NOT NULL,
            request_date DATE NOT NULL,
            status VARCHAR(50) DEFAULT 'Pending',
            approver_email VARCHAR(200),
            approved_by VARCHAR(200),
            approved_at DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- SITE UPDATE REQUESTS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS site_update_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_number VARCHAR(50) UNIQUE NOT NULL,
            request_type VARCHAR(50) NOT NULL,
            site_id INTEGER REFERENCES sites(id),
            site_code VARCHAR(50),
            requested_changes JSON,
            reason_for_change TEXT NOT NULL,
            requested_by VARCHAR(200) NOT NULL,
            requested_by_email VARCHAR(200) NOT NULL,
            request_date DATE NOT NULL,
            status VARCHAR(50) DEFAULT 'Pending',
            approver_email VARCHAR(200),
            approved_by VARCHAR(200),
            approved_at DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- PROJECT UPDATE REQUESTS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS project_update_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_number VARCHAR(50) UNIQUE NOT NULL,
            request_type VARCHAR(50) NOT NULL,
            project_id INTEGER REFERENCES projects(id),
            project_code VARCHAR(50),
            requested_changes JSON,
            reason_for_change TEXT NOT NULL,
            requested_by VARCHAR(200) NOT NULL,
            requested_by_email VARCHAR(200) NOT NULL,
            request_date DATE NOT NULL,
            status VARCHAR(50) DEFAULT 'Pending',
            approver_email VARCHAR(200),
            approved_by VARCHAR(200),
            approved_at DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- CONTROL UPDATE REQUESTS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS control_update_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_number VARCHAR(50) UNIQUE NOT NULL,
            request_type VARCHAR(50) NOT NULL,
            control_id INTEGER REFERENCES controls(id),
            control_number VARCHAR(50),
            requested_changes JSON,
            reason_for_change TEXT NOT NULL,
            requested_by VARCHAR(200) NOT NULL,
            requested_by_email VARCHAR(200) NOT NULL,
            request_date DATE NOT NULL,
            status VARCHAR(50) DEFAULT 'Pending',
            approver_email VARCHAR(200),
            approved_by VARCHAR(200),
            approved_at DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- AUDIT LOG ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name VARCHAR(100) NOT NULL,
            record_id INTEGER NOT NULL,
            action VARCHAR(50) NOT NULL,
            old_values TEXT,
            new_values TEXT,
            changed_fields TEXT,
            user_email VARCHAR(200) NOT NULL,
            user_ip VARCHAR(50),
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # --- USER SESSIONS ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER REFERENCES employees(id),
            employee_email VARCHAR(200) NOT NULL,
            access_token VARCHAR(500) UNIQUE NOT NULL,
            refresh_token VARCHAR(500) UNIQUE,
            access_token_expires_at DATETIME NOT NULL,
            refresh_token_expires_at DATETIME NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            ip_address VARCHAR(50),
            user_agent TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            last_activity_at DATETIME,
            logged_out_at DATETIME
        )
    """)
    
    # --- BACKGROUND JOB QUEUE ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS background_job_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id VARCHAR(200) UNIQUE NOT NULL,
            job_type VARCHAR(100) NOT NULL,
            job_name VARCHAR(200),
            job_params TEXT,
            status VARCHAR(50) DEFAULT 'Pending',
            priority INTEGER DEFAULT 5,
            progress_percentage INTEGER DEFAULT 0,
            result TEXT,
            error_message TEXT,
            retry_count INTEGER DEFAULT 0,
            max_retries INTEGER DEFAULT 3,
            started_by VARCHAR(200),
            started_at DATETIME,
            completed_at DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    print("  All tables created successfully")


def verify_import(conn):
    """Print summary of imported data."""
    print("\n\n========================================")
    print("  DATA IMPORT VERIFICATION")
    print("========================================")
    cursor = conn.cursor()
    
    tables = [
        'roles', 'teams', 'employees', 'sites', 'projects', 'controls',
        'activities_central_repository', 'issue_log', 'activity_notes',
        'sprints', 'templates', 'useful_links', 'change_hub', 'sop_approvers',
        'general_requests', 'mec_status',
        'cr_update_requests', 'wt_update_requests', 'employee_update_requests',
        'site_update_requests', 'project_update_requests', 'control_update_requests',
    ]
    
    for table in tables:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"  {table:45s} {count:>8,} rows")
        except Exception as e:
            print(f"  {table:45s} ERROR: {e}")
    
    print("========================================\n")


def main():
    print("=" * 50)
    print("  Controllership Central - CSV Data Import")
    print("=" * 50)
    print(f"  CSV Source: {CSV_ROOT}")
    print(f"  Database:   {DB_PATH}")
    
    # Connect to SQLite
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA foreign_keys=OFF")  # Disable FK checks during import
    
    try:
        # Step 1: Create tables
        create_tables(conn)
        
        # Step 2: Import master data (no FK dependencies)
        import_roles(conn)
        import_teams(conn)
        
        # Step 3: Import entities with FK to master data
        import_employees(conn)
        import_sites(conn)
        import_projects(conn)
        import_controls(conn)
        
        # Step 4: Import main data (depends on sites, employees)
        import_activities(conn)
        
        # Step 5: Import related data
        import_issues(conn)
        import_activity_notes(conn)
        
        # Step 6: Import supporting data
        import_sprints(conn)
        import_templates(conn)
        import_useful_links(conn)
        import_change_hub(conn)
        import_sop_approvers(conn)
        import_general_requests(conn)
        import_mec_status(conn)
        
        # Step 7: Import update requests
        import_update_requests(conn, 'Central Repository Record Update Request.csv', 
                             'cr_update_requests', 'CRUR')
        import_update_requests(conn, 'Work Transition Record Update Request.csv', 
                             'wt_update_requests', 'WTUR')
        import_update_requests(conn, 'Employee Record Update Request.csv', 
                             'employee_update_requests', 'EUR')
        import_update_requests(conn, 'Sites Record Update Request.csv', 
                             'site_update_requests', 'SUR')
        import_update_requests(conn, 'Projects Record Update Request.csv', 
                             'project_update_requests', 'PUR')
        import_update_requests(conn, 'Controls Record Update Request.csv', 
                             'control_update_requests', 'CUR')
        
        # Step 8: Re-enable FK and verify
        conn.execute("PRAGMA foreign_keys=ON")
        verify_import(conn)
        
        print("Import completed successfully!")
        
    except Exception as e:
        print(f"\nFATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()


if __name__ == '__main__':
    main()
