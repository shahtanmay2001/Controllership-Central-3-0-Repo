"""
Employee Email Migration Script
================================
1. Replaces the employees table with data from Employee (1).csv (correct emails)
2. Updates email columns across all related tables by matching employee names
3. Adds missing email columns to issue_log and populates them via FK joins

Run from ControllershipCentral_WebApp directory:
    python update_employee_emails.py

Database: backend/controllership_central.db
CSV:      ../Employee (1).csv  (relative to this script)
"""

import csv
import os
import sqlite3
import sys
from datetime import datetime

# -----------------------------------------------------------------------
# Paths
# -----------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(SCRIPT_DIR, 'backend', 'controllership_central.db')
CSV_PATH = os.path.join(os.path.dirname(SCRIPT_DIR), 'Employee (1).csv')

# -----------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------
def norm(name: str) -> str:
    """Lowercase + strip for lookup."""
    if not name:
        return ''
    return name.strip().lower()

def build_name_keys(csv_name: str):
    """
    Given CSV name like 'De la Cruz, Anabell', yield lookup keys:
      - 'de la cruz, anabell'   (as-is lowercase)
      - 'anabell de la cruz'    (First Last)
      - 'de la cruz anabell'    (no comma)
    """
    n = csv_name.strip()
    lower = n.lower()
    yield lower
    if ',' in n:
        parts = n.split(',', 1)
        last = parts[0].strip()
        first = parts[1].strip()
        yield f"{first} {last}".lower()   # First Last
        yield f"{last} {first}".lower()   # Last First (no comma)
    else:
        parts = n.split()
        if len(parts) >= 2:
            first = parts[0]
            last = ' '.join(parts[1:])
            yield f"{last}, {first}".lower()   # Last, First
            yield f"{last} {first}".lower()

def col_exists(cur, table, col):
    """Check if a column exists in a table."""
    cur.execute(f"PRAGMA table_info({table})")
    return any(row[1] == col for row in cur.fetchall())

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

# -----------------------------------------------------------------------
# Step 1 – Load CSV
# -----------------------------------------------------------------------
def load_csv(path):
    employees = []
    with open(path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            emp = {
                'csv_id':            row.get('ID', '').strip(),
                'employee_number':   row.get('Title', '').strip(),       # E-number
                'employee_name':     row.get('Employee Name', '').strip(),
                'employee_email':    row.get('Employee Email', '').strip().lower(),
                'user_type':         row.get('User Type', '').strip(),
                'location':          row.get('Employee Location', '').strip(),
                'status':            row.get('Employee Status', '').strip(),
                'role_id':           row.get('Role ID', '').strip() or None,
            }
            if emp['employee_email']:  # skip rows with no email
                employees.append(emp)
    return employees

# -----------------------------------------------------------------------
# Step 2 – Build name → email lookup dict
# -----------------------------------------------------------------------
def build_lookup(employees):
    lookup = {}
    for emp in employees:
        email = emp['employee_email']
        for key in build_name_keys(emp['employee_name']):
            if key:
                lookup[key] = email
        # Also map employee_number → email
        if emp['employee_number']:
            lookup[emp['employee_number'].lower()] = email
    return lookup

def find_email(lookup, name: str):
    if not name:
        return None
    return lookup.get(norm(name))

# -----------------------------------------------------------------------
# Step 3 – Replace employees table
# -----------------------------------------------------------------------
def replace_employees(con, cur, employees):
    log(f"Replacing employees table with {len(employees)} records from CSV ...")

    # Check existing table structure
    cur.execute("PRAGMA table_info(employees)")
    existing_cols = {row[1] for row in cur.fetchall()}
    log(f"  Existing employee columns: {sorted(existing_cols)}")

    # Truncate
    cur.execute("DELETE FROM employees")
    log("  Cleared existing rows.")

    inserted = 0
    skipped  = 0
    now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')

    for emp in employees:
        is_active = 1 if emp['status'].lower() == 'active' else 0
        try:
            # Build insert dynamically – only use columns that exist
            cols  = ['employee_number', 'employee_name', 'employee_email',
                     'user_type', 'is_active', 'created_at', 'updated_at']
            vals  = [emp['employee_number'], emp['employee_name'],
                     emp['employee_email'], emp['user_type'],
                     is_active, now, now]

            if 'location' in existing_cols:
                cols.append('location')
                vals.append(emp['location'])

            if 'role_id' in existing_cols and emp['role_id']:
                # role_id in DB is FK integer; only set if numeric
                if emp['role_id'].isdigit():
                    cols.append('role_id')
                    vals.append(int(emp['role_id']))

            placeholders = ', '.join(['?'] * len(cols))
            col_str      = ', '.join(cols)
            cur.execute(
                f"INSERT INTO employees ({col_str}) VALUES ({placeholders})",
                vals
            )
            inserted += 1
        except sqlite3.IntegrityError as e:
            # Duplicate email or number – update instead
            try:
                cur.execute("""
                    UPDATE employees
                    SET employee_name = ?, employee_email = ?, user_type = ?,
                        is_active = ?, updated_at = ?
                    WHERE employee_number = ?
                """, (emp['employee_name'], emp['employee_email'],
                      emp['user_type'], is_active, now,
                      emp['employee_number']))
                skipped += 1
            except Exception as e2:
                log(f"    WARNING – could not insert/update {emp['employee_number']}: {e2}")

    con.commit()
    log(f"  Done: {inserted} inserted, {skipped} updated via fallback.")

# -----------------------------------------------------------------------
# Step 4 – Update activities_central_repository emails
# -----------------------------------------------------------------------
def update_activity_emails(con, cur, lookup):
    log("Updating activities_central_repository email columns ...")

    # Fetch all rows that need updating
    cur.execute("""
        SELECT id, first_owner, first_owner_email,
               second_owner, second_owner_email,
               crm_name, responsible_name,
               controller_name, controller_email
        FROM activities_central_repository
    """)
    rows = cur.fetchall()
    log(f"  Found {len(rows)} activity rows.")

    updated_first  = 0
    updated_second = 0
    updated_ctrl   = 0
    no_match       = set()

    for row in rows:
        (rid, first_owner, first_email,
         second_owner, second_email,
         crm_name, responsible_name,
         ctrl_name, ctrl_email) = row

        changes = {}

        # First owner email
        if first_owner:
            email = find_email(lookup, first_owner)
            if email and email != (first_email or '').lower():
                changes['first_owner_email'] = email
                updated_first += 1
            elif not email and first_owner:
                no_match.add(first_owner)

        # Second owner email
        if second_owner:
            email = find_email(lookup, second_owner)
            if email and email != (second_email or '').lower():
                changes['second_owner_email'] = email
                updated_second += 1
            elif not email and second_owner:
                no_match.add(second_owner)

        # Controller email (already a column)
        if ctrl_name:
            email = find_email(lookup, ctrl_name)
            if email and email != (ctrl_email or '').lower():
                changes['controller_email'] = email
                updated_ctrl += 1

        if changes:
            set_clause = ', '.join(f"{k} = ?" for k in changes)
            vals = list(changes.values()) + [rid]
            cur.execute(
                f"UPDATE activities_central_repository SET {set_clause} WHERE id = ?",
                vals
            )

    con.commit()
    log(f"  Updated: first_owner_email={updated_first}, "
        f"second_owner_email={updated_second}, controller_email={updated_ctrl}")
    if no_match:
        log(f"  WARNING – {len(no_match)} names not found in CSV (sample): "
            f"{list(no_match)[:10]}")

# -----------------------------------------------------------------------
# Step 5 – Update work_transitions emails
# -----------------------------------------------------------------------
def update_work_transition_emails(con, cur, lookup):
    log("Updating work_transitions email columns ...")

    cur.execute("PRAGMA table_info(work_transitions)")
    wt_cols = {row[1] for row in cur.fetchall()}

    select_cols = ['id', 'from_owner', 'to_owner',
                   'future_sop_approver_name']
    optional = ['from_owner_email', 'to_owner_email', 'future_sop_approver_email']
    for c in optional:
        if c not in wt_cols:
            log(f"  Column {c} missing from work_transitions – adding it ...")
            cur.execute(f"ALTER TABLE work_transitions ADD COLUMN {c} VARCHAR(200)")
    con.commit()

    cur.execute(f"""
        SELECT id, from_owner, to_owner, future_sop_approver_name,
               from_owner_email, to_owner_email, future_sop_approver_email
        FROM work_transitions
    """)
    rows = cur.fetchall()
    log(f"  Found {len(rows)} work transition rows.")

    upd_from = upd_to = upd_sop = 0
    no_match = set()

    for row in rows:
        (rid, from_owner, to_owner, sop_name,
         from_email, to_email, sop_email) = row
        changes = {}

        if from_owner:
            email = find_email(lookup, from_owner)
            if email and email != (from_email or '').lower():
                changes['from_owner_email'] = email
                upd_from += 1
            elif not email:
                no_match.add(from_owner)

        if to_owner:
            email = find_email(lookup, to_owner)
            if email and email != (to_email or '').lower():
                changes['to_owner_email'] = email
                upd_to += 1
            elif not email:
                no_match.add(to_owner)

        if sop_name:
            email = find_email(lookup, sop_name)
            if email and email != (sop_email or '').lower():
                changes['future_sop_approver_email'] = email
                upd_sop += 1
            elif not email:
                no_match.add(sop_name)

        if changes:
            set_clause = ', '.join(f"{k} = ?" for k in changes)
            vals = list(changes.values()) + [rid]
            cur.execute(
                f"UPDATE work_transitions SET {set_clause} WHERE id = ?",
                vals
            )

    con.commit()
    log(f"  Updated: from_owner_email={upd_from}, to_owner_email={upd_to}, "
        f"future_sop_approver_email={upd_sop}")
    if no_match:
        log(f"  WARNING – {len(no_match)} names not found in CSV (sample): "
            f"{list(no_match)[:10]}")

# -----------------------------------------------------------------------
# Step 6 – Add and populate email columns in issue_log
# -----------------------------------------------------------------------
def update_issue_log_emails(con, cur):
    log("Updating issue_log email columns via FK joins to employees ...")

    # Define new email columns to add, each linked to an existing FK column
    new_email_cols = [
        ('trainer_email',            'trainer_id'),
        ('trainee_email',            'trainee_id'),
        ('project_manager_email',    'project_manager_id'),
        ('transition_manager_email', 'transition_manager_id'),
        ('resolution_owner_email',   'resolution_owner_id'),
    ]

    cur.execute("PRAGMA table_info(issue_log)")
    issue_cols = {row[1] for row in cur.fetchall()}

    for email_col, fk_col in new_email_cols:
        if email_col not in issue_cols:
            log(f"  Adding column: issue_log.{email_col}")
            cur.execute(f"ALTER TABLE issue_log ADD COLUMN {email_col} VARCHAR(200)")
        else:
            log(f"  Column issue_log.{email_col} already exists – will update values.")

    con.commit()

    # Populate each email column by joining to employees on the FK
    for email_col, fk_col in new_email_cols:
        cur.execute(f"""
            UPDATE issue_log
            SET {email_col} = (
                SELECT employee_email
                FROM employees
                WHERE employees.id = issue_log.{fk_col}
            )
            WHERE {fk_col} IS NOT NULL
        """)
        log(f"  Populated {email_col} from employees via {fk_col}: "
            f"{cur.rowcount} rows updated.")

    con.commit()
    log("  issue_log email columns done.")

# -----------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------
def main():
    # Validate paths
    if not os.path.exists(DB_PATH):
        print(f"ERROR: Database not found: {DB_PATH}")
        sys.exit(1)
    if not os.path.exists(CSV_PATH):
        print(f"ERROR: CSV not found: {CSV_PATH}")
        sys.exit(1)

    log("=" * 60)
    log("Controllership Central – Employee Email Migration")
    log("=" * 60)
    log(f"DB  : {DB_PATH}")
    log(f"CSV : {CSV_PATH}")
    log("")

    # Load CSV
    log("Loading Employee CSV ...")
    employees = load_csv(CSV_PATH)
    log(f"  Loaded {len(employees)} employees with valid emails.")

    # Build name lookup
    lookup = build_lookup(employees)
    log(f"  Built lookup with {len(lookup)} name/number keys.")
    log("")

    # Connect to DB
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("PRAGMA journal_mode=WAL")
    cur.execute("PRAGMA foreign_keys=OFF")   # Off during bulk ops

    try:
        # Step 3 – Replace employees
        replace_employees(con, cur, employees)
        log("")

        # Step 4 – Update activities
        update_activity_emails(con, cur, lookup)
        log("")

        # Step 5 – Update work transitions
        update_work_transition_emails(con, cur, lookup)
        log("")

        # Step 6 – Update issue log
        update_issue_log_emails(con, cur)
        log("")

    finally:
        cur.execute("PRAGMA foreign_keys=ON")
        con.close()

    log("=" * 60)
    log("Migration completed successfully.")
    log("Restart the backend server for changes to take effect.")
    log("=" * 60)

if __name__ == '__main__':
    main()
