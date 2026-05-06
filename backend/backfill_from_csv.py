"""
Backfill script: Populate new database columns from original CSV source data.
This reads the original SP-exported CSV files and updates the DB rows that were
previously imported with only a subset of columns.

Matches by:
  - Activities: line_number (Title column in CSV)
  - Sites: site_code (Entity ID column in CSV)
  - Projects: project_code (ID column in CSV)
  - Controls: control_number (ID column in CSV)
"""
import csv
import sqlite3
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "controllership_central.db")
CSV_DIR = os.path.join(BASE_DIR, "..", "..")  # CC Extract root


def backfill_activities(cursor):
    """Backfill 16+ new activity columns from Activities Central Repository.csv"""
    csv_path = os.path.join(CSV_DIR, "Activities Central Repository.csv")
    if not os.path.exists(csv_path):
        print(f"  SKIP: {csv_path} not found")
        return

    # CSV column indices (from header analysis):
    # [0] ID, [1] Title (=line_number), [2] Region, [3] Activity Location,
    # [4] Site ID, [5] Site, [6] Segment, [7] Process(Level2), [8] SubProcess(Level3),
    # [9] ActivityDetails(Level4), [10] ActivityType, [11] FinStatementCategory,
    # [12] NormalizedActivityName, [13] Purpose, [14] SystemApplication,
    # [15] Frequency, [16] WorkDayKPI, [17] TimeKPI, [18] Week,
    # [19] TotalEstimatedTime, [20] EstTime, [21] EmployeeID,
    # [22] ActivityCurrentOwner, [23] CRM_ID, [24] CRM_Name,
    # [25] ResponsibleID, [26] ResponsibleName, [27] ActivityCurrentTeamOwner,
    # [28] NorthStar, [29] ActivityStatus, [30] InTransitionScope,
    # [31] InOptimizationScope, [32] InMonthEndCheckListScope,
    # [33] S.No., [34] ControlID, [35] SOPLink, [36] GFA_FSC, [37] SOP

    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        headers = next(reader)

        # Build lookup: Title (line_number) -> row data
        rows = []
        for row in reader:
            if len(row) < 38:
                continue
            rows.append(row)

    print(f"  Read {len(rows)} rows from Activities CSV")

    # Build a batch update
    update_sql = """
        UPDATE activities_central_repository SET
            activity_location = ?,
            fin_statement_category = ?,
            normalized_activity_name = ?,
            purpose = ?,
            system_application = ?,
            north_star = ?,
            gfa_fsc = ?,
            workday_kpi = ?,
            time_kpi = ?,
            week = ?,
            total_estimated_time = ?,
            est_time = ?,
            sequential_number = ?,
            employee_id = ?,
            crm_id = ?,
            crm_name = ?,
            responsible_id = ?,
            responsible_name = ?,
            current_team_owner = ?,
            control_id = ?,
            sop_link = ?,
            sop_exist = ?,
            in_transition_scope = ?,
            in_optimization_scope = ?
        WHERE line_number = ?
    """

    batch = []
    for row in rows:
        title = row[1].strip() if row[1] else None
        if not title:
            continue
        params = (
            row[3].strip() or None,       # activity_location
            row[11].strip() or None,       # fin_statement_category
            row[12].strip() or None,       # normalized_activity_name
            row[13].strip() or None,       # purpose
            row[14].strip() or None,       # system_application
            row[28].strip() or None,       # north_star
            row[36].strip() or None,       # gfa_fsc
            row[16].strip() or None,       # workday_kpi
            row[17].strip() or None,       # time_kpi
            row[18].strip() or None,       # week
            row[19].strip() or None,       # total_estimated_time
            row[20].strip() or None,       # est_time
            row[33].strip() or None,       # sequential_number (S.No.)
            row[21].strip() or None,       # employee_id
            row[23].strip() or None,       # crm_id
            row[24].strip() or None,       # crm_name
            row[25].strip() or None,       # responsible_id
            row[26].strip() or None,       # responsible_name
            row[27].strip() or None,       # current_team_owner
            row[34].strip() or None,       # control_id
            row[35].strip() or None,       # sop_link
            row[37].strip() or None,       # sop_exist (SOP column: Yes/No)
            row[30].strip() or None,       # in_transition_scope
            row[31].strip() or None,       # in_optimization_scope
            title,                         # WHERE line_number = ?
        )
        batch.append(params)

    cursor.executemany(update_sql, batch)
    print(f"  Updated {cursor.rowcount} activity rows with new fields")


def backfill_sites(cursor):
    """Backfill site columns from Sites.csv"""
    csv_path = os.path.join(CSV_DIR, "Sites.csv")
    if not os.path.exists(csv_path):
        print(f"  SKIP: {csv_path} not found")
        return

    # CSV: [0]ID, [1]EntityID, [2]SiteName, [3]Site, [4]Sector, [5]Segment,
    #       [6]Division, [7]Region, [8]Zone, [9]Country, [10]ControllerID,
    #       [11]ControllerName, [12]ControllerEmail

    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        headers = next(reader)
        rows = list(reader)

    print(f"  Read {len(rows)} rows from Sites CSV")

    update_sql = """
        UPDATE sites SET
            site = ?,
            sector = ?,
            division = ?,
            zone = ?,
            country = ?,
            controller_id = ?,
            controller_name = ?
        WHERE site_code = ?
    """

    batch = []
    for row in rows:
        if len(row) < 12:
            continue
        entity_id = row[1].strip() if row[1] else None
        if not entity_id:
            continue
        params = (
            row[3].strip() or None,   # site (numeric)
            row[4].strip() or None,   # sector
            row[6].strip() or None,   # division
            row[8].strip() or None,   # zone
            row[9].strip() or None,   # country
            row[10].strip() or None,  # controller_id
            row[11].strip() or None,  # controller_name
            entity_id,                # WHERE site_code = ?
        )
        batch.append(params)

    cursor.executemany(update_sql, batch)
    print(f"  Updated {cursor.rowcount} site rows")


def backfill_projects(cursor):
    """Backfill project columns from Projects.csv"""
    csv_path = os.path.join(CSV_DIR, "Projects.csv")
    if not os.path.exists(csv_path):
        print(f"  SKIP: {csv_path} not found")
        return

    # CSV: [0]ID, [1]ProjectName, [2]ProjectManager, [3]ProjectManagerID,
    #       [4]TransitionManager, [5]TransitionManagerID, [6]StartDate,
    #       [7]EndDate, [8]ProjectLocation

    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        headers = next(reader)
        rows = list(reader)

    print(f"  Read {len(rows)} rows from Projects CSV")

    update_sql = """
        UPDATE projects SET
            project_manager_id = ?,
            transition_manager = ?,
            transition_manager_id = ?,
            project_location = ?
        WHERE project_code = ?
    """

    batch = []
    for row in rows:
        if len(row) < 9:
            continue
        proj_id = row[0].strip() if row[0] else None
        if not proj_id:
            continue
        params = (
            row[3].strip() or None,   # project_manager_id
            row[4].strip() or None,   # transition_manager
            row[5].strip() or None,   # transition_manager_id
            row[8].strip() or None,   # project_location
            proj_id,                  # WHERE project_code = ?
        )
        batch.append(params)

    cursor.executemany(update_sql, batch)
    print(f"  Updated {cursor.rowcount} project rows")


def backfill_controls(cursor):
    """Backfill control columns from Controls.csv"""
    csv_path = os.path.join(CSV_DIR, "Controls.csv")
    if not os.path.exists(csv_path):
        print(f"  SKIP: {csv_path} not found")
        return

    # CSV: [0]ID, [1]ControlName, [2]Process, [3]ControlDescription,
    #       [4]Frequency, [5]NorthStarOwnership, [6]ARCSRelated

    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        headers = next(reader)
        rows = list(reader)

    print(f"  Read {len(rows)} rows from Controls CSV")

    update_sql = """
        UPDATE controls SET
            process = COALESCE(?, process),
            north_star_ownership = COALESCE(?, north_star_ownership),
            arcs_related = COALESCE(?, arcs_related)
        WHERE control_number = ?
    """

    batch = []
    for row in rows:
        if len(row) < 7:
            continue
        ctrl_id = row[0].strip() if row[0] else None
        if not ctrl_id:
            continue
        params = (
            row[2].strip() or None,   # process
            row[5].strip() or None,   # north_star_ownership
            row[6].strip() or None,   # arcs_related
            ctrl_id,                  # WHERE control_number = ?
        )
        batch.append(params)

    cursor.executemany(update_sql, batch)
    print(f"  Updated {cursor.rowcount} control rows")


def verify_backfill(cursor):
    """Print verification counts"""
    print("\n=== VERIFICATION ===")
    checks = [
        ("activities_central_repository", "activity_location"),
        ("activities_central_repository", "sop_link"),
        ("activities_central_repository", "north_star"),
        ("activities_central_repository", "employee_id"),
        ("activities_central_repository", "control_id"),
        ("activities_central_repository", "current_team_owner"),
        ("activities_central_repository", "system_application"),
        ("activities_central_repository", "workday_kpi"),
        ("activities_central_repository", "fin_statement_category"),
        ("activities_central_repository", "in_transition_scope"),
        ("sites", "country"),
        ("sites", "zone"),
        ("sites", "controller_name"),
        ("sites", "site"),
        ("projects", "project_location"),
        ("projects", "transition_manager"),
        ("controls", "north_star_ownership"),
        ("controls", "arcs_related"),
    ]
    for table, col in checks:
        cursor.execute(f"SELECT count(*) FROM {table} WHERE {col} IS NOT NULL AND {col} != ''")
        filled = cursor.fetchone()[0]
        cursor.execute(f"SELECT count(*) FROM {table}")
        total = cursor.fetchone()[0]
        pct = (filled / total * 100) if total > 0 else 0
        status = "OK" if pct > 50 else ("PARTIAL" if pct > 0 else "EMPTY")
        print(f"  {table}.{col}: {filled}/{total} ({pct:.0f}%) [{status}]")


def main():
    if not os.path.exists(DB_PATH):
        print(f"ERROR: Database not found at {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("=" * 60)
    print("BACKFILL: Populating new columns from CSV source data")
    print("=" * 60)

    print("\n--- Activities ---")
    backfill_activities(cursor)

    print("\n--- Sites ---")
    backfill_sites(cursor)

    print("\n--- Projects ---")
    backfill_projects(cursor)

    print("\n--- Controls ---")
    backfill_controls(cursor)

    conn.commit()

    verify_backfill(cursor)

    conn.close()
    print("\n" + "=" * 60)
    print("BACKFILL COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
