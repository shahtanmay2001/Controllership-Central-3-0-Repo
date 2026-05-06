import sqlite3

conn = sqlite3.connect('controllership_central.db')
cur = conn.cursor()

# Check employees
cur.execute('SELECT id, employee_number, employee_name, employee_email FROM employees LIMIT 5')
print('=== SAMPLE EMPLOYEES ===')
for r in cur.fetchall():
    print(f'  id={r[0]}, num={r[1]}, name={r[2]}, email={r[3]}')

cur.execute('SELECT COUNT(*) FROM employees')
print(f'Total employees: {cur.fetchone()[0]}')

# Check CRM/Responsible IDs in activities
cur.execute("""
    SELECT crm_id, crm_name, responsible_id, responsible_name 
    FROM activities_central_repository 
    WHERE crm_id IS NOT NULL AND crm_id != '' 
    LIMIT 5
""")
print('\n=== SAMPLE CRM/RESPONSIBLE DATA ===')
for r in cur.fetchall():
    print(f'  crm_id={r[0]}, crm_name={r[1]}, resp_id={r[2]}, resp_name={r[3]}')

# Check if employee IDs match (is crm_id = employees.id?)
cur.execute("""
    SELECT a.crm_id, a.crm_name, e.employee_name, e.employee_email 
    FROM activities_central_repository a
    JOIN employees e ON CAST(a.crm_id AS INTEGER) = e.id
    WHERE a.crm_id IS NOT NULL AND a.crm_id != ''
    LIMIT 5
""")
print('\n=== CRM ID JOIN TEST (crm_id = employees.id) ===')
for r in cur.fetchall():
    print(f'  crm_id={r[0]}, crm_name={r[1]}, emp_name={r[2]}, emp_email={r[3]}')

# Same for responsible_id
cur.execute("""
    SELECT a.responsible_id, a.responsible_name, e.employee_name, e.employee_email 
    FROM activities_central_repository a
    JOIN employees e ON CAST(a.responsible_id AS INTEGER) = e.id
    WHERE a.responsible_id IS NOT NULL AND a.responsible_id != ''
    LIMIT 5
""")
print('\n=== RESPONSIBLE ID JOIN TEST (responsible_id = employees.id) ===')
for r in cur.fetchall():
    print(f'  resp_id={r[0]}, resp_name={r[1]}, emp_name={r[2]}, emp_email={r[3]}')

conn.close()
