"""
Backfill script: Populate newly added columns from original CSV data.
Fills activity, site, and project fields that were present in the original 
Power Platform data but not captured during initial import.
"""
import csv
import sqlite3
import os

BASE = os.path.dirname(os.path.dirname(__file__))  # CC Extract folder
DB_PATH = os.path.join(os.path.dirname(__file__), "controllership_central.db")


def backfill():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    cursor = conn.cursor()

    # ── 1. BACKFILL SITES from Sites.csv ──
    print("\n=== BACKFILLING SITES ===")
    sites_csv = os.path.join(BASE, "Sites.csv")
    if os.path.exists(sites_csv):
        with open(sites_csv, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            updated = 0
            for row in reader:
                entity_id = row.get("Entity ID", "").strip()
                if not entity_id:
                    continue
                # Find matching site by site_code (which starts with P or is the entity_id)
                # During import, site_code was set as "P" + entity_id or similar
                cursor.execute(
                    "SELECT id, site_code FROM sites WHERE site_code LIKE ? OR site_code = ?",
                    (f"%{entity_id}%", entity_id)
                )
                matches = cursor.fetchall()
                for sid, scode in matches:
                    cursor.execute("""
                        UPDATE sites SET
                            site = ?,
                            sector = COALESCE(sector, ?),
                            division = COALESCE(division, ?),
                            zone = ?,
                            country = ?,
                            controller_id = ?,
                            controller_name = ?
                        WHERE id = ?
                    """, (
                        row.get("Site", "").strip() or None,
                        row.get("Sector", "").strip() or None,
                        row.get("Division", "").strip() or None,
                        row.get("Zone", "").strip() or None,
                        row.get("Country", "").strip() or None,
                        row.get("Controller ID", "").strip() or None,
                        row.get("Controller Name", "").strip() or None,
                        sid,
                    ))
                    updated += 1
        print(f"  Updated {updated} site records")
    else:
        print(f"  Sites.csv not found at {sites_csv}")

    # ── 2. BACKFILL PROJECTS from Projects.csv ──
    print("\n=== BACKFILLING PROJECTS ===")
    projects_csv = os.path.join(BASE, "Projects.csv")
    if os.path.exists(projects_csv):
        with open(projects_csv, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            updated = 0
            for row in reader:
                proj_name = row.get("Project Name", "").strip()
                if not proj_name:
                    continue
                cursor.execute(
                    "UPDATE projects SET project_manager_id=?, transition_manager=?, transition_manager_id=?, project_location=? WHERE project_name=?",
                    (
                        row.get("Project Manager ID", "").strip() or None,
                        row.get("Transition Manager", "").strip() or None,
                        row.get("Transition Manager ID", "").strip() or None,
                        row.get("Project Location", "").strip() or None,
                        proj_name,
                    )
                )
                if cursor.rowcount > 0:
                    updated += 1
        print(f"  Updated {updated} project records")
    else:
        print(f"  Projects.csv not found at {projects_csv}")

    # ── 3. BACKFILL ACTIVITIES from Activities Central Repository.csv ──
    print("\n=== BACKFILLING ACTIVITIES ===")
    activities_csv = os.path.join(BASE, "Activities Central Repository.csv")
    if os.path.exists(activities_csv):
        with open(activities_csv, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            updated = 0
            batch = []
            for row in reader:
                title = row.get("Title", "").strip()
                if not title:
                    continue
                batch.append((
                    row.get("Activity Location", "").strip() or None,
                    row.get("Fin Statement Category", "").strip() or None,
                    row.get("Normalized Activity Name", "").strip() or None,
                    row.get("Purpose", "").strip() or None,
                    row.get("System Application", "").strip() or None,
                    row.get("North Star", "").strip() or None,
                    row.get("GFA FSC", "").strip() or None,
                    row.get("Work Day KPI", "").strip() or None,
                    row.get("Time KPI", "").strip() or None,
                    row.get("Week", "").strip() or None,
                    row.get("Total Estimated Time in Minutes as per volume", "").strip() or None,
                    row.get("Est Time in hr as per frequency ", "").strip() or None,  # note trailing space
                    row.get("S.No.", "").strip() or None,
                    row.get("Employee ID", "").strip() or None,
                    row.get("CRM ID", "").strip() or None,
                    row.get("CRM Name", "").strip() or None,
                    row.get("Responsible ID ", "").strip() or None,  # note trailing space
                    row.get("Responsible Name", "").strip() or None,
                    row.get("Activity Current Team Owner", "").strip() or None,
                    row.get("Control ID", "").strip() or None,
                    row.get("SOP Link", "").strip() or None,
                    row.get("SOP", "").strip() or None,
                    row.get("In Transition Scope", "").strip() or None,
                    row.get("In Optimization Scope", "").strip() or None,
                    str(title),  # line_number match
                ))
                if len(batch) >= 500:
                    cursor.executemany("""
                        UPDATE activities_central_repository SET
                            activity_location=?, fin_statement_category=?,
                            normalized_activity_name=?, purpose=?,
                            system_application=?, north_star=?, gfa_fsc=?,
                            workday_kpi=?, time_kpi=?, week=?,
                            total_estimated_time=?, est_time=?,
                            sequential_number=?, employee_id=?,
                            crm_id=?, crm_name=?,
                            responsible_id=?, responsible_name=?,
                            current_team_owner=?, control_id=?,
                            sop_link=?, sop_exist=?,
                            in_transition_scope=?, in_optimization_scope=?
                        WHERE line_number=?
                    """, batch)
                    updated += len(batch)
                    batch = []

            if batch:
                cursor.executemany("""
                    UPDATE activities_central_repository SET
                        activity_location=?, fin_statement_category=?,
                        normalized_activity_name=?, purpose=?,
                        system_application=?, north_star=?, gfa_fsc=?,
                        workday_kpi=?, time_kpi=?, week=?,
                        total_estimated_time=?, est_time=?,
                        sequential_number=?, employee_id=?,
                        crm_id=?, crm_name=?,
                        responsible_id=?, responsible_name=?,
                        current_team_owner=?, control_id=?,
                        sop_link=?, sop_exist=?,
                        in_transition_scope=?, in_optimization_scope=?
                    WHERE line_number=?
                """, batch)
                updated += len(batch)

        print(f"  Processed {updated} activity records")
    else:
        print(f"  Activities CSV not found at {activities_csv}")

    conn.commit()
    conn.close()
    print("\n✓ Backfill completed!")


if __name__ == "__main__":
    backfill()
