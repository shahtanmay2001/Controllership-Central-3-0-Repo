"""
Migration script to add Power Apps fields to issue_log table
Run this after updating the IssueLog model
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "controllership_central.db")

NEW_COLUMNS = [
    ("activity_phase", "VARCHAR(100)"),
    ("central_repository_id", "INTEGER"),
    ("activity_details", "VARCHAR(500)"),
    ("project_name", "VARCHAR(300)"),
    ("project_id", "INTEGER"),
    ("site", "VARCHAR(100)"),
    ("segment", "VARCHAR(100)"),
    ("region", "VARCHAR(100)"),
    ("requestor", "VARCHAR(200)"),
    ("trainer_id", "INTEGER"),
    ("trainer_name", "VARCHAR(200)"),
    ("trainee_id", "INTEGER"),
    ("trainee_name", "VARCHAR(200)"),
    ("project_manager_id", "INTEGER"),
    ("project_manager_name", "VARCHAR(200)"),
    ("transition_manager_id", "INTEGER"),
    ("transition_manager_name", "VARCHAR(200)"),
    ("pm_tm_comments", "TEXT"),
    ("resolution_owner_id", "INTEGER"),
    ("resolution_owner", "VARCHAR(200)"),
    ("resolution_owner_comments", "TEXT"),
]


def migrate():
    print(f"Connecting to database: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get existing columns
    cursor.execute("PRAGMA table_info(issue_log)")
    existing_columns = {row[1] for row in cursor.fetchall()}
    print(f"Existing columns: {len(existing_columns)}")
    
    # Add new columns if they don't exist
    added = 0
    for col_name, col_type in NEW_COLUMNS:
        if col_name not in existing_columns:
            try:
                cursor.execute(f"ALTER TABLE issue_log ADD COLUMN {col_name} {col_type}")
                print(f"  Added column: {col_name} ({col_type})")
                added += 1
            except sqlite3.OperationalError as e:
                if "duplicate column name" not in str(e).lower():
                    print(f"  Error adding {col_name}: {e}")
        else:
            print(f"  Column already exists: {col_name}")
    
    conn.commit()
    conn.close()
    print(f"\nMigration complete. Added {added} new columns.")


if __name__ == "__main__":
    migrate()
