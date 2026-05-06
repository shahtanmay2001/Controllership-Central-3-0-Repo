"""
Migration script: Add missing fields to align with Power Automate flow field mappings.
This adds columns that were identified as gaps during the comprehensive flow audit.
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "controllership_central.db")


def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    def add_column_if_not_exists(table, column, col_type="TEXT"):
        cursor.execute(f"PRAGMA table_info({table})")
        existing = [row[1] for row in cursor.fetchall()]
        if column not in existing:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")
            print(f"  + {table}.{column} ({col_type})")
        else:
            print(f"  = {table}.{column} already exists")

    # ── SITES TABLE ──
    print("\n=== SITES TABLE ===")
    add_column_if_not_exists("sites", "site", "VARCHAR(50)")
    add_column_if_not_exists("sites", "sector", "VARCHAR(100)")
    add_column_if_not_exists("sites", "division", "VARCHAR(100)")
    add_column_if_not_exists("sites", "zone", "VARCHAR(100)")
    add_column_if_not_exists("sites", "country", "VARCHAR(100)")
    add_column_if_not_exists("sites", "controller_id", "VARCHAR(50)")
    add_column_if_not_exists("sites", "controller_name", "VARCHAR(200)")

    # ── PROJECTS TABLE ──
    print("\n=== PROJECTS TABLE ===")
    add_column_if_not_exists("projects", "project_manager_id", "VARCHAR(50)")
    add_column_if_not_exists("projects", "transition_manager", "VARCHAR(200)")
    add_column_if_not_exists("projects", "transition_manager_id", "VARCHAR(50)")
    add_column_if_not_exists("projects", "project_location", "VARCHAR(200)")

    # ── CONTROLS TABLE ──
    print("\n=== CONTROLS TABLE ===")
    add_column_if_not_exists("controls", "process", "VARCHAR(100)")
    add_column_if_not_exists("controls", "north_star_ownership", "VARCHAR(200)")
    add_column_if_not_exists("controls", "arcs_related", "VARCHAR(50)")

    # ── ACTIVITIES TABLE ──
    print("\n=== ACTIVITIES_CENTRAL_REPOSITORY TABLE ===")
    add_column_if_not_exists("activities_central_repository", "activity_location", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "fin_statement_category", "VARCHAR(200)")
    add_column_if_not_exists("activities_central_repository", "normalized_activity_name", "VARCHAR(300)")
    add_column_if_not_exists("activities_central_repository", "purpose", "VARCHAR(500)")
    add_column_if_not_exists("activities_central_repository", "system_application", "VARCHAR(200)")
    add_column_if_not_exists("activities_central_repository", "north_star", "VARCHAR(200)")
    add_column_if_not_exists("activities_central_repository", "gfa_fsc", "VARCHAR(200)")
    add_column_if_not_exists("activities_central_repository", "workday_kpi", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "time_kpi", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "week", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "total_estimated_time", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "est_time", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "sequential_number", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "employee_id", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "crm_id", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "crm_name", "VARCHAR(200)")
    add_column_if_not_exists("activities_central_repository", "responsible_id", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "responsible_name", "VARCHAR(200)")
    add_column_if_not_exists("activities_central_repository", "current_team_owner", "VARCHAR(200)")
    add_column_if_not_exists("activities_central_repository", "control_id", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "sop_link", "VARCHAR(500)")
    add_column_if_not_exists("activities_central_repository", "sop_exist", "VARCHAR(50)")
    add_column_if_not_exists("activities_central_repository", "in_transition_scope", "VARCHAR(10)")
    add_column_if_not_exists("activities_central_repository", "in_optimization_scope", "VARCHAR(10)")

    # ── WORK_TRANSITIONS TABLE ──
    print("\n=== WORK_TRANSITIONS TABLE ===")
    add_column_if_not_exists("work_transitions", "segment", "VARCHAR(50)")
    add_column_if_not_exists("work_transitions", "activity_description", "TEXT")
    add_column_if_not_exists("work_transitions", "current_team_owner", "VARCHAR(200)")
    add_column_if_not_exists("work_transitions", "current_owner_id", "VARCHAR(50)")
    add_column_if_not_exists("work_transitions", "process", "VARCHAR(100)")
    add_column_if_not_exists("work_transitions", "subprocess", "VARCHAR(200)")
    add_column_if_not_exists("work_transitions", "sop_link", "VARCHAR(500)")
    add_column_if_not_exists("work_transitions", "frequency", "VARCHAR(50)")
    add_column_if_not_exists("work_transitions", "workday_kpi", "VARCHAR(50)")
    add_column_if_not_exists("work_transitions", "time_kpi", "VARCHAR(50)")
    add_column_if_not_exists("work_transitions", "week_field", "VARCHAR(50)")
    add_column_if_not_exists("work_transitions", "total_estimated_time", "VARCHAR(50)")
    add_column_if_not_exists("work_transitions", "est_time", "VARCHAR(50)")
    add_column_if_not_exists("work_transitions", "cross_training_status", "VARCHAR(50) DEFAULT 'Not Started'")
    add_column_if_not_exists("work_transitions", "guided_status", "VARCHAR(50) DEFAULT 'Not Started'")
    add_column_if_not_exists("work_transitions", "unguided_status", "VARCHAR(50) DEFAULT 'Not Started'")

    conn.commit()

    # ── BACKFILL existing data from concatenated fields ──
    print("\n=== BACKFILLING EXISTING DATA ===")

    # Backfill sites: split 'location' (currently "Sector / Division") into sector and division
    cursor.execute("SELECT id, location FROM sites WHERE location IS NOT NULL AND sector IS NULL")
    sites_to_fix = cursor.fetchall()
    for sid, loc in sites_to_fix:
        if loc and "/" in loc:
            parts = [p.strip() for p in loc.split("/", 1)]
            cursor.execute("UPDATE sites SET sector=?, division=? WHERE id=?",
                           (parts[0], parts[1] if len(parts) > 1 else None, sid))
    print(f"  Backfilled {len(sites_to_fix)} sites sector/division from location")

    # Backfill controls: extract process, north_star_ownership, arcs_related from description
    cursor.execute("SELECT id, control_description FROM controls WHERE control_description IS NOT NULL AND process IS NULL")
    controls_to_fix = cursor.fetchall()
    import re
    for cid, desc in controls_to_fix:
        if not desc:
            continue
        process_match = re.search(r'\nProcess:\s*(.*?)(?:\n|$)', desc)
        ns_match = re.search(r'\nNorth Star:\s*(.*?)(?:\n|$)', desc)
        arcs_match = re.search(r'\nARCS Related:\s*(.*?)(?:\n|$)', desc)
        
        process_val = process_match.group(1).strip() if process_match else None
        ns_val = ns_match.group(1).strip() if ns_match else None
        arcs_val = arcs_match.group(1).strip() if arcs_match else None
        
        # Clean the description: remove the appended metadata lines
        clean_desc = desc
        for pattern in [r'\nProcess:.*', r'\nFrequency:.*', r'\nNorth Star:.*', r'\nARCS Related:.*']:
            clean_desc = re.sub(pattern, '', clean_desc)
        clean_desc = clean_desc.strip()
        
        cursor.execute(
            "UPDATE controls SET process=?, north_star_ownership=?, arcs_related=?, control_description=? WHERE id=?",
            (process_val, ns_val, arcs_val, clean_desc, cid)
        )
    print(f"  Backfilled {len(controls_to_fix)} controls process/north_star/arcs from description")

    conn.commit()
    conn.close()
    print("\n✓ Migration completed successfully!")


if __name__ == "__main__":
    migrate()
