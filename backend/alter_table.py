"""
ALTER TABLE script to add new columns and populate them with data.
Adds: title, activity_type_category, crm_email, responsible_email
"""
import sqlite3

DB_PATH = 'controllership_central.db'

def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    print("=== STEP 1: Adding new columns ===")
    
    # Add columns (IF NOT EXISTS not supported in SQLite ALTER TABLE, so check first)
    existing_cols = [row[1] for row in cur.execute('PRAGMA table_info(activities_central_repository)').fetchall()]
    
    new_columns = {
        'title': 'VARCHAR(100)',
        'activity_type_category': 'VARCHAR(200)',
        'crm_email': 'VARCHAR(200)',
        'responsible_email': 'VARCHAR(200)',
    }
    
    for col_name, col_type in new_columns.items():
        if col_name not in existing_cols:
            cur.execute(f'ALTER TABLE activities_central_repository ADD COLUMN {col_name} {col_type}')
            print(f'  Added column: {col_name} ({col_type})')
        else:
            print(f'  Column already exists: {col_name}')
    
    conn.commit()
    
    print("\n=== STEP 2: Populating 'title' from 'line_number' ===")
    cur.execute("""
        UPDATE activities_central_repository 
        SET title = line_number 
        WHERE title IS NULL AND line_number IS NOT NULL
    """)
    print(f'  Updated {cur.rowcount} rows')
    conn.commit()
    
    print("\n=== STEP 3: Populating 'crm_email' from employees table (via crm_name) ===")
    cur.execute("""
        UPDATE activities_central_repository 
        SET crm_email = (
            SELECT e.employee_email 
            FROM employees e 
            WHERE LOWER(TRIM(e.employee_name)) = LOWER(TRIM(activities_central_repository.crm_name))
            LIMIT 1
        )
        WHERE crm_name IS NOT NULL AND crm_name != '' AND crm_email IS NULL
    """)
    print(f'  Updated {cur.rowcount} rows')
    conn.commit()
    
    print("\n=== STEP 4: Populating 'responsible_email' from employees table (via responsible_name) ===")
    cur.execute("""
        UPDATE activities_central_repository 
        SET responsible_email = (
            SELECT e.employee_email 
            FROM employees e 
            WHERE LOWER(TRIM(e.employee_name)) = LOWER(TRIM(activities_central_repository.responsible_name))
            LIMIT 1
        )
        WHERE responsible_name IS NOT NULL AND responsible_name != '' AND responsible_email IS NULL
    """)
    print(f'  Updated {cur.rowcount} rows')
    conn.commit()
    
    # Also populate first_owner_email where missing (using first_owner name)
    print("\n=== STEP 5: Filling missing 'first_owner_email' from employees table ===")
    cur.execute("""
        UPDATE activities_central_repository 
        SET first_owner_email = (
            SELECT e.employee_email 
            FROM employees e 
            WHERE LOWER(TRIM(e.employee_name)) = LOWER(TRIM(activities_central_repository.first_owner))
            LIMIT 1
        )
        WHERE first_owner IS NOT NULL AND first_owner != '' AND (first_owner_email IS NULL OR first_owner_email = '')
    """)
    print(f'  Updated {cur.rowcount} rows')
    conn.commit()
    
    print("\n=== VERIFICATION ===")
    
    # Verify results
    cur.execute("SELECT COUNT(*) FROM activities_central_repository WHERE title IS NOT NULL AND title != ''")
    print(f'  Rows with title: {cur.fetchone()[0]}')
    
    cur.execute("SELECT COUNT(*) FROM activities_central_repository WHERE crm_email IS NOT NULL AND crm_email != ''")
    print(f'  Rows with crm_email: {cur.fetchone()[0]}')
    
    cur.execute("SELECT COUNT(*) FROM activities_central_repository WHERE responsible_email IS NOT NULL AND responsible_email != ''")
    print(f'  Rows with responsible_email: {cur.fetchone()[0]}')
    
    cur.execute("SELECT COUNT(*) FROM activities_central_repository WHERE first_owner_email IS NOT NULL AND first_owner_email != ''")
    print(f'  Rows with first_owner_email: {cur.fetchone()[0]}')
    
    # Show sample
    cur.execute("""
        SELECT title, crm_name, crm_email, responsible_name, responsible_email, first_owner, first_owner_email
        FROM activities_central_repository 
        WHERE crm_email IS NOT NULL AND crm_email != ''
        LIMIT 3
    """)
    print('\n=== SAMPLE RESULTS ===')
    for r in cur.fetchall():
        print(f'  title={r[0]}, crm={r[1]}|{r[2]}, resp={r[3]}|{r[4]}, owner={r[5]}|{r[6]}')
    
    # Show unmatched responsible names
    cur.execute("""
        SELECT DISTINCT responsible_name 
        FROM activities_central_repository 
        WHERE responsible_name IS NOT NULL AND responsible_name != '' 
        AND responsible_email IS NULL
        LIMIT 10
    """)
    unmatched = cur.fetchall()
    if unmatched:
        print(f'\n=== UNMATCHED RESPONSIBLE NAMES (sample) ===')
        for r in unmatched:
            print(f'  {r[0]}')
    
    conn.close()
    print("\n✓ Done! All columns added and populated.")


if __name__ == '__main__':
    main()
