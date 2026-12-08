
import sqlite3
import json
from pathlib import Path
from datetime import datetime


# Database location
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "assessment.db"


def get_connection():
    """Create and return a database connection."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


def create_tables():
    """Create all required database tables."""

    conn = get_connection()
    cursor = conn.cursor()

    # PM Master
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS PMs (
            pm_id TEXT PRIMARY KEY,
            pm_name TEXT NOT NULL,
            email TEXT NOT NULL,
            vertical TEXT
        )
    """)

    # Project Master
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Projects (
            project_id TEXT PRIMARY KEY,
            project_name TEXT NOT NULL,
            project_description TEXT,
            project_status TEXT DEFAULT 'Active',
            start_date TEXT
        )
    """)

    # PM and Project Mapping
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS PM_Project_Mapping (
            pm_id TEXT,
            project_id TEXT,
            PRIMARY KEY (pm_id, project_id),
            FOREIGN KEY (pm_id) REFERENCES PMs(pm_id),
            FOREIGN KEY (project_id) REFERENCES Projects(project_id)
        )
    """)

    # Questionnaire Submissions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Submissions (
            submission_id INTEGER PRIMARY KEY AUTOINCREMENT,
            pm_id TEXT NOT NULL,
            pm_responses TEXT NOT NULL,
            project_responses TEXT NOT NULL,
            submitted_at TEXT NOT NULL,
            FOREIGN KEY (pm_id) REFERENCES PMs(pm_id)
        )
    """)

    conn.commit()
    conn.close()


def insert_sample_data():
    """Insert dummy PMs, projects and their mappings."""

    conn = get_connection()
    cursor = conn.cursor()

    # Sample PMs
    pms = [
        ("PM001", "Yash B", "yashb@example.com", "Data Engineering"),
        ("PM002", "test", "test@example.com", "Analytics"),
        ("PM003", "ved", "ved@example.com", "Cloud Solutions")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO PMs
        (pm_id, pm_name, email, vertical)
        VALUES (?, ?, ?, ?)
    """, pms)

    # Sample Projects
    projects = [
        ("PR001", "ETL Modernization",
         "Modernization of legacy ETL pipelines",
         "Active", "2025-06-01"),

        ("PR002", "Data Migration",
         "Migration of on-premise data to cloud",
         "Active", "2025-08-15"),

        ("PR003", "Customer Analytics",
         "Development of customer analytics platform",
         "Active", "2025-09-01"),

        ("PR004", "Cloud Data Platform",
         "Building a centralized cloud data platform",
         "Active", "2025-10-01"),

        ("PR005", "Reporting Automation",
         "Automating enterprise reporting workflows",
         "Active", "2025-11-01")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO Projects
        (project_id, project_name, project_description,
         project_status, start_date)
        VALUES (?, ?, ?, ?, ?)
    """, projects)

    # PM-to-Project Mapping
    mappings = [
        ("PM001", "PR001"),
        ("PM001", "PR002"),
        ("PM002", "PR003"),
        ("PM002", "PR004"),
        ("PM002", "PR005"),
        ("PM003", "PR001"),
        ("PM003", "PR005")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO PM_Project_Mapping
        (pm_id, project_id)
        VALUES (?, ?)
    """, mappings)

    conn.commit()
    conn.close()


def get_all_pms():
    """Retrieve all PM records."""

    conn = get_connection()

    rows = conn.execute("""
        SELECT * FROM PMs ORDER BY pm_name
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def get_pm_details(pm_id):
    """Retrieve details for a specific PM."""

    conn = get_connection()

    row = conn.execute("""
        SELECT * FROM PMs WHERE pm_id = ?
    """, (pm_id,)).fetchone()

    conn.close()

    return dict(row) if row else None


def get_pm_projects(pm_id):
    """Retrieve all active projects assigned to a PM."""

    conn = get_connection()

    rows = conn.execute("""
        SELECT p.*
        FROM Projects p
        INNER JOIN PM_Project_Mapping m
            ON p.project_id = m.project_id
        WHERE m.pm_id = ?
          AND p.project_status = 'Active'
        ORDER BY p.project_name
    """, (pm_id,)).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def save_submission(pm_id, pm_responses, project_responses):
    """Save a completed questionnaire submission."""

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO Submissions (
            pm_id,
            pm_responses,
            project_responses,
            submitted_at
        )
        VALUES (?, ?, ?, ?)
    """, (
        pm_id,
        json.dumps(pm_responses),
        json.dumps(project_responses),
        datetime.now().isoformat(timespec="seconds")
    ))

    submission_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return submission_id


def get_all_submissions():
    """Retrieve all questionnaire submissions."""

    conn = get_connection()

    rows = conn.execute("""
        SELECT
            s.submission_id,
            s.pm_id,
            p.pm_name,
            p.email,
            s.pm_responses,
            s.project_responses,
            s.submitted_at
        FROM Submissions s
        INNER JOIN PMs p ON s.pm_id = p.pm_id
        ORDER BY s.submitted_at DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


# Initialize database and sample data
def initialize_database():
    create_tables()
    insert_sample_data()
