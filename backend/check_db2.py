import sqlite3

conn = sqlite3.connect('controllership_central.db')
cur = conn.cursor()

# The CSV Employee IDs start at 186, 187, etc. (from CSV "ID" column)
# But DB auto-increment starts at 1269
# Let's check if there's a mapping via employee_id field in activities

# Check what employee_id values look like in activities
cur.execute("""
    SELECT employee_id, first_owner, first_owner_email 
    FROM activities_central_repository 
    WHERE employee_id IS NOT NULL AND employee_id != ''
    LIMIT 5
""")
print('=== EMPLOYEE_ID IN ACTIVITIES ===')
for r in cur.fetchall():
    print(f'  employee_id={r[0]}, owner={r[1]}, email={r[2]}')

# The CSV had IDs like 186, 264, 895...
# crm_id is 1049, 536... responsible_id is 987, 553...
# These look like the ORIGINAL SharePoint item IDs from Employee CSV
# Employee CSV: ID=186 (SP item ID), Title=E4086804 (emp number)

# So crm_id/responsible_id = Employee CSV "ID" column (SharePoint ID)
# But our DB employees.id is auto-generated starting at 1269

# Let's check: is there any column that stores the original CSV ID?
# The employee_id in activities (e.g. 186) matches CSV Employee ID column!
# So crm_id=1049 should match an employee whose CSV ID was 1049

# Let's verify: employee_id=186 in activities should be "De la Cruz, Anabell" (first row in CSV)
cur.execute("SELECT first_owner FROM activities_central_repository WHERE employee_id = '186' LIMIT 1")
result = cur.fetchone()
print(f'\nemployee_id=186 maps to owner: {result}')

# Employee CSV ID 186 = De la Cruz, Anabell
# So the IDs in crm_id/responsible_id/employee_id are the ORIGINAL CSV IDs

# We need a lookup: original_csv_id -> email
# But our employees table doesn't store the original CSV ID directly
# Let's check if IDs are offset: CSV starts at 186, DB starts at 1269
# Offset would be 1269 - 186 = 1083

# Test: crm_id=1049 -> DB id would be 1049 + 1083 = 2132?
cur.execute("SELECT id, employee_name, employee_email FROM employees WHERE id = 2132")
result = cur.fetchone()
print(f'\nDB id 2132: {result}')

# Or maybe we just match by name since names are unique enough
cur.execute("""
    SELECT a.crm_id, a.crm_name, e.id, e.employee_name, e.employee_email
    FROM activities_central_repository a
    JOIN employees e ON LOWER(TRIM(a.crm_name)) = LOWER(TRIM(e.employee_name))
    WHERE a.crm_id IS NOT NULL AND a.crm_id != ''
    LIMIT 5
""")
print('\n=== CRM NAME JOIN TEST ===')
for r in cur.fetchall():
    print(f'  crm_id={r[0]}, crm_name={r[1]}, emp_id={r[2]}, emp_name={r[3]}, email={r[4]}')

# Same for responsible
cur.execute("""
    SELECT a.responsible_id, a.responsible_name, e.id, e.employee_name, e.employee_email
    FROM activities_central_repository a
    JOIN employees e ON LOWER(TRIM(a.responsible_name)) = LOWER(TRIM(e.employee_name))
    WHERE a.responsible_id IS NOT NULL AND a.responsible_id != ''
    LIMIT 5
""")
print('\n=== RESPONSIBLE NAME JOIN TEST ===')
for r in cur.fetchall():
    print(f'  resp_id={r[0]}, resp_name={r[1]}, emp_id={r[2]}, emp_name={r[3]}, email={r[4]}')

# Count matches
cur.execute("""
    SELECT COUNT(*) FROM activities_central_repository a
    JOIN employees e ON LOWER(TRIM(a.crm_name)) = LOWER(TRIM(e.employee_name))
    WHERE a.crm_name IS NOT NULL AND a.crm_name != ''
""")
print(f'\nCRM name matches: {cur.fetchone()[0]}')

cur.execute("""
    SELECT COUNT(*) FROM activities_central_repository a
    JOIN employees e ON LOWER(TRIM(a.responsible_name)) = LOWER(TRIM(e.employee_name))
    WHERE a.responsible_name IS NOT NULL AND a.responsible_name != ''
""")
print(f'Responsible name matches: {cur.fetchone()[0]}')

# Total with crm_name populated
cur.execute("SELECT COUNT(*) FROM activities_central_repository WHERE crm_name IS NOT NULL AND crm_name != ''")
print(f'Total rows with crm_name: {cur.fetchone()[0]}')

cur.execute("SELECT COUNT(*) FROM activities_central_repository WHERE responsible_name IS NOT NULL AND responsible_name != ''")
print(f'Total rows with responsible_name: {cur.fetchone()[0]}')

conn.close()
