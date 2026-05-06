import sqlite3

db = r'c:\Users\E0788434\Downloads\CC Extract\ControllershipCentral_WebApp\backend\controllership_central.db'
con = sqlite3.connect(db)
cur = con.cursor()

# Employees spot-check
cur.execute('SELECT employee_name, employee_email FROM employees LIMIT 5')
print('=== Employees (first 5) ===')
for r in cur.fetchall():
    print(r)

cur.execute('SELECT COUNT(*) FROM employees')
print(f'  Total: {cur.fetchone()[0]} employees')

# Activities spot-check
cur.execute('SELECT first_owner_email FROM activities_central_repository WHERE first_owner_email IS NOT NULL LIMIT 3')
print('\n=== Activities first_owner_email (sample) ===')
for r in cur.fetchall():
    print(r)

# Work transitions spot-check
cur.execute('SELECT from_owner_email FROM work_transitions WHERE from_owner_email IS NOT NULL LIMIT 3')
print('\n=== Work Transitions from_owner_email (sample) ===')
for r in cur.fetchall():
    print(r)

# Issue log columns
cur.execute('PRAGMA table_info(issue_log)')
cols = [c[1] for c in cur.fetchall() if 'email' in c[1]]
print('\n=== Issue Log email columns ===', cols)

cur.execute('SELECT resolution_owner_email FROM issue_log WHERE resolution_owner_email IS NOT NULL LIMIT 3')
print('  resolution_owner_email samples:')
for r in cur.fetchall():
    print(' ', r)

con.close()
print('\nVerification complete.')
