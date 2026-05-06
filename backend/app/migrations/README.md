# Data Migration Scripts

This directory contains scripts to migrate data from SharePoint CSV exports to the PostgreSQL database.

## Overview

The migration process imports 24 SharePoint lists in the correct order to maintain referential integrity.

## Prerequisites

1. **Database Setup**: Ensure PostgreSQL database is created and configured in `.env`
2. **CSV Files**: Place all exported CSV files in a directory
3. **Dependencies**: Install required packages: `pip install -r requirements.txt`

## Migration Order

The scripts import data in this sequence:

### Phase 1: Master Data
- `Role.csv` → roles table
- `Teams.csv` → teams table
- `Sites.csv` → sites table
- `Projects.csv` → projects table
- `Controls.csv` → controls table

### Phase 2: Employees
- `Employee (1).csv` → employees table
- Auto-generates usernames and passwords
- Creates password report: `employee_passwords.txt`

### Phase 3: Activities
- `Activities Central Repository.csv` → activities_central_repository table
- Links to sites and employees

### Phase 4: Work Transitions (Future)
- `Work Transition Record Update Request.csv` → work_transitions table

### Phase 5: Issues & Notes (Future)
- `Issue Log.csv` → issue_logs table
- `Activity Notes.csv` → activity_notes table

### Phase 6: Month End Checklist (Future)
- `Month End Checklist Status.csv` → month_end_checklist table

### Phase 7: Update Requests (Future)
- `Central Repository Record Update Request.csv`
- `Employee Record Update Request.csv`
- `Sites Record Update Request.csv`
- `Projects Record Update Request.csv`
- `Controls Record Update Request.csv`

### Phase 8: Supporting Tables (Future)
- `SOP Approvers.csv`
- `Sprint.csv`
- `Templates Repository.csv`
- `Solutions Useful Links.csv`
- `Change Hub.csv`
- `General Request Tracker.csv`

## Usage

### Basic Migration

```bash
cd backend/app/migrations
python migrate_data.py /path/to/csv/directory
```

Example:
```bash
python migrate_data.py "C:/Users/E0788434/Downloads/CC Extract"
```

### What Gets Created

1. **Database Records**: All data imported into respective tables
2. **Password Report**: `employee_passwords.txt` with credentials for new users
3. **Migration Log**: `migration_YYYYMMDD_HHMMSS.log` with detailed progress
4. **Admin User**: Default admin account (admin@eaton.com / Admin@123)

## Features

### Progress Tracking
- Real-time progress updates every 100 records
- Estimated time remaining
- Import rate (records/second)

### Error Handling
- Continues on errors, logs all failures
- Detailed error messages with row numbers
- Rollback on critical failures

### Data Validation
- Required field validation
- Email format validation
- Duplicate detection
- Foreign key validation

### Performance Optimizations
- Batch inserts (500-1000 records per batch)
- Lookup maps to avoid repeated queries
- Connection pooling

## Files

- **migrate_data.py** - Main orchestrator script
- **import_utils.py** - Utility functions (CSV reading, data cleaning, progress tracking)
- **import_master_data.py** - Import roles, teams, sites, projects, controls
- **import_employees.py** - Import employees, generate passwords
- **import_activities.py** - Import activities central repository
- **import_work_transitions.py** - Import work transitions (coming soon)
- **import_issues.py** - Import issues and notes (coming soon)
- **import_mec.py** - Import month end checklist (coming soon)
- **import_requests.py** - Import update requests (coming soon)
- **import_supporting.py** - Import supporting tables (coming soon)

## Data Cleaning

The scripts automatically handle:
- **BOM removal** from UTF-8 files
- **Whitespace trimming**
- **Empty string to NULL conversion**
- **String truncation** to fit column lengths
- **Email normalization** (lowercase, validation)
- **Date parsing** (multiple formats supported)
- **Boolean conversion** (Yes/No, True/False, 1/0)

## Security

### Default Admin Account
The migration creates a default admin account:
- **Email**: admin@eaton.com
- **Password**: Admin@123

⚠️ **IMPORTANT**: Change this password immediately after first login!

### Employee Passwords
- Random 12-character passwords generated
- Contains letters, numbers, and symbols
- Saved to `employee_passwords.txt` (distribute securely)
- Users should change on first login

## Troubleshooting

### "CSV file not found"
- Check file path is correct
- Ensure CSV filename matches exactly (case-sensitive on Linux)
- Try with full absolute path

### "Missing required fields"
- Check CSV column headers match expected names
- Remove any BOM characters from CSV files
- Ensure CSV is properly quoted/escaped

### "Duplicate key violation"
- Data may have been partially imported
- Truncate tables and re-run, OR
- Scripts detect duplicates and skip/update

### "Foreign key constraint fails"
- Master data must be imported before dependent data
- Check that Sites/Employees CSV was imported successfully
- Review migration order in logs

### Performance Issues
- Large datasets (200K+ rows) may take 10-30 minutes
- Check database connection pool settings
- Increase batch_size in import scripts if needed
- Monitor memory usage during import

## Verification Queries

After migration, verify data:

```sql
-- Check record counts
SELECT 'Roles' as table_name, COUNT(*) as count FROM roles
UNION ALL
SELECT 'Teams', COUNT(*) FROM teams
UNION ALL
SELECT 'Sites', COUNT(*) FROM sites
UNION ALL
SELECT 'Projects', COUNT(*) FROM projects
UNION ALL
SELECT 'Controls', COUNT(*) FROM controls
UNION ALL
SELECT 'Employees', COUNT(*) FROM employees
UNION ALL
SELECT 'Activities', COUNT(*) FROM activities_central_repository;

-- Check for missing foreign keys
SELECT COUNT(*) as activities_without_site
FROM activities_central_repository
WHERE site_id IS NULL AND site_name IS NOT NULL;

SELECT COUNT(*) as activities_without_owner
FROM activities_central_repository
WHERE current_owner_id IS NULL AND current_owner_name IS NOT NULL;

-- Check admin user
SELECT id, email, full_name, is_admin, is_active
FROM employees
WHERE is_admin = true;
```

## Logs

Migration logs include:
- Start/end timestamps
- Records processed per table
- Error details with row numbers
- Import rates and timing
- Summary statistics

Example log location: `migration_20260219_143022.log`

## Next Steps

After successful migration:

1. **Verify Data**: Run verification queries above
2. **Change Admin Password**: Login and change default password
3. **Distribute Credentials**: Send passwords to employees securely
4. **Test Application**: Login with test user and verify functionality
5. **Enable Remaining Imports**: Uncomment Phase 4-8 imports in migrate_data.py
6. **Schedule Incremental Updates**: Set up process for ongoing data sync

## Support

For issues or questions:
1. Check migration log file for detailed errors
2. Review this README for common issues
3. Verify CSV file format matches expected structure
4. Check database connection and credentials in `.env`
