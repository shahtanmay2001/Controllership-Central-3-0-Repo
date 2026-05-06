"""
Work Transitions migration: Add missing columns + seed WT records from activities
"""
import sqlite3

DB = "controllership_central.db"

def main():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    # 1. Add missing columns
    new_cols = [
        ("sop_status", "VARCHAR(50) DEFAULT 'Not Started'"),
        ("sprint", "VARCHAR(100)"),
        ("project_id", "VARCHAR(50)"),
        ("project_name", "VARCHAR(200)"),
        ("future_team_owner", "VARCHAR(200)"),
        ("future_sop_approver_name", "VARCHAR(200)"),
        ("future_sop_approver_email", "VARCHAR(200)"),
        ("data_gathering_id", "VARCHAR(100)"),
    ]
    existing = [r[1] for r in c.execute("PRAGMA table_info(work_transitions)").fetchall()]
    for col, typ in new_cols:
        if col not in existing:
            c.execute(f"ALTER TABLE work_transitions ADD COLUMN {col} {typ}")
            print(f"  Added column: {col}")
        else:
            print(f"  Exists: {col}")
    conn.commit()

    # 2. Seed WT records from activities with in_transition_scope = 'Yes'
    c.execute("SELECT COUNT(*) FROM work_transitions")
    wt_count = c.fetchone()[0]
    if wt_count > 0:
        print(f"\nWork transitions table already has {wt_count} rows, skipping seed.")
    else:
        print("\nSeeding work_transitions from activities with in_transition_scope='Yes'...")
        c.execute("""
            SELECT id, line_number, site_code, site_name, region, segment,
                   activity_description, current_team_owner, employee_id,
                   activity_type, sub_activity, sop_link, frequency,
                   workday_kpi, time_kpi, week, total_estimated_time, est_time,
                   first_owner, first_owner_email
            FROM activities_central_repository
            WHERE in_transition_scope = 'Yes' AND (is_deleted = 0 OR is_deleted IS NULL)
        """)
        acts = c.fetchall()
        print(f"  Found {len(acts)} activities in transition scope")

        inserted = 0
        for a in acts:
            (aid, ln, sc, sn, reg, seg, desc, cto, coid,
             proc, subp, sop, freq, wkpi, tkpi, wk, tet, et,
             fowner, fowner_email) = a
            dgid = ln  # use line_number as data_gathering_id
            c.execute("""
                INSERT INTO work_transitions (
                    activity_id, line_number, phase, phase_status, transition_type,
                    from_owner, from_owner_email, site_code, site_name, region, segment,
                    activity_description, current_team_owner, current_owner_id,
                    process, subprocess, sop_link, frequency,
                    workday_kpi, time_kpi, week_field, total_estimated_time, est_time,
                    cross_training_status, guided_status, unguided_status,
                    sop_status, data_gathering_id,
                    completion_percentage, is_on_schedule, is_active, is_escalated,
                    created_by, created_at
                ) VALUES (
                    ?, ?, 'Cross Training', 'Not Started', 'New',
                    ?, ?, ?, ?, ?, ?,
                    ?, ?, ?,
                    ?, ?, ?, ?,
                    ?, ?, ?, ?, ?,
                    'Not Started', 'Not Started', 'Not Started',
                    'Not Started', ?,
                    0, 1, 1, 0,
                    'system', datetime('now')
                )
            """, (aid, ln, fowner, fowner_email, sc, sn, reg, seg,
                  desc, cto, coid, proc, subp, sop, freq,
                  wkpi, tkpi, wk, tet, et, dgid))
            inserted += 1

        conn.commit()
        print(f"  Inserted {inserted} work transition records")

    conn.close()
    print("\nMigration complete!")


if __name__ == "__main__":
    main()
