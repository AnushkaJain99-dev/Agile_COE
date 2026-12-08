
import json
import uuid
from datetime import datetime, timezone

import streamlit as st
from google.cloud import bigquery

from config import CACHE_TTL_SECONDS, DATASET, PROJECT_ID
from questions import PM_QUESTIONS, PROJECT_QUESTIONS, response_columns

PMS_TABLE = f"{PROJECT_ID}.{DATASET}.pms"
PROJECTS_TABLE = f"{PROJECT_ID}.{DATASET}.projects"
RESPONSES_TABLE = f"{PROJECT_ID}.{DATASET}.responses"

_client = None


def get_client():
    """Create the BigQuery client once and reuse it."""
    global _client
    if _client is None:
        _client = bigquery.Client(project=PROJECT_ID)
    return _client


def run_query(query, parameters=None):
    """Run a query and return rows as plain dicts."""
    job_config = bigquery.QueryJobConfig(query_parameters=parameters or [])
    rows = get_client().query(query, job_config=job_config).result()
    return [dict(row.items()) for row in rows]


@st.cache_resource
def initialize_database():
    """
    Runs once per app start. Adds any question from questions.py that is
    missing from the responses table, so new questions need no manual
    ALTER TABLE. The tables themselves are created in the BigQuery console
    and filled by load_master_data.py.
    """

    existing = {
        field.name
        for field in get_client().get_table(RESPONSES_TABLE).schema
    }

    for column in response_columns():
        if column not in existing:
            get_client().query(
                f"ALTER TABLE `{RESPONSES_TABLE}` "
                f"ADD COLUMN IF NOT EXISTS {column} STRING"
            ).result()


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def get_all_pms():
    """Retrieve all PM records."""

    return run_query(f"""
        SELECT
            pm_id,
            pm_name,
            COALESCE(pm_email, '') AS email,
            vertical
        FROM `{PMS_TABLE}`
        ORDER BY pm_name
    """)


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def get_pm_details(pm_id):
    """Retrieve details for a specific PM."""

    rows = run_query(f"""
        SELECT
            pm_id,
            pm_name,
            COALESCE(pm_email, '') AS email,
            vertical
        FROM `{PMS_TABLE}`
        WHERE pm_id = @pm_id
    """, [bigquery.ScalarQueryParameter("pm_id", "STRING", pm_id)])

    return rows[0] if rows else None


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def get_pm_projects(pm_id):
    """Retrieve all active projects assigned to a PM."""

    return run_query(f"""
        SELECT
            project_code AS project_id,
            project_name,
            CONCAT('Customer: ', customer_name) AS project_description,
            start_date
        FROM `{PROJECTS_TABLE}`
        WHERE pm_id = @pm_id
          AND status = 'Active'
        ORDER BY project_name
    """, [bigquery.ScalarQueryParameter("pm_id", "STRING", pm_id)])


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def get_pm_by_email(email):
    """Find the PM whose work email matches the signed-in user."""

    if not email:
        return None

    rows = run_query(f"""
        SELECT
            pm_id,
            pm_name,
            COALESCE(pm_email, '') AS email,
            vertical
        FROM `{PMS_TABLE}`
        WHERE LOWER(pm_email) = @email
    """, [bigquery.ScalarQueryParameter("email", "STRING", email.lower())])

    return rows[0] if rows else None


def to_text(value):
    """Store every answer as text (None stays empty)."""
    return None if value is None else str(value)


def save_submission(pm_id, pm_responses, project_responses):
    """
    Save a completed questionnaire.
    One row is written per project, with the PM-level answers repeated.
    Returns the new submission id.
    """

    submission_id = str(uuid.uuid4())
    submitted_at = datetime.now(timezone.utc).isoformat()

    rows = []

    for project_code, responses in project_responses.items():

        row = {
            "submission_id": submission_id,
            "submitted_at": submitted_at,
            "pm_id": pm_id,
            "project_code": project_code,
        }

        for question in PM_QUESTIONS:
            row[question["key"]] = to_text(pm_responses.get(question["key"]))

        for question in PROJECT_QUESTIONS:
            row[question["key"]] = to_text(responses.get(question["key"]))

        rows.append(row)

    # Columns come from questions.py, so the schema always matches the form
    schema = [
        bigquery.SchemaField("submission_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("submitted_at", "TIMESTAMP"),
        bigquery.SchemaField("pm_id", "STRING"),
        bigquery.SchemaField("project_code", "STRING"),
    ] + [
        bigquery.SchemaField(column, "STRING")
        for column in response_columns()
    ]

    # Load job (not streaming insert), so rows can be edited or deleted
    # right after saving. Raises an error if the load fails.
    job_config = bigquery.LoadJobConfig(
        schema=schema,
        write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
    )

    job = get_client().load_table_from_json(
        rows, RESPONSES_TABLE, job_config=job_config
    )
    job.result()

    # New data was written, so drop cached reads (Admin View included)
    st.cache_data.clear()

    return submission_id


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def get_all_submissions():
    """
    Retrieve all submissions in the shape the admin view expects:
    one dict per submission, with the answers as JSON strings.
    """

    answer_columns = ", ".join(f"r.{column}" for column in response_columns())

    rows = run_query(f"""
        SELECT
            r.submission_id,
            r.submitted_at,
            r.pm_id,
            COALESCE(p.pm_name, '') AS pm_name,
            COALESCE(p.pm_email, '') AS email,
            r.project_code,
            COALESCE(pr.project_name, r.project_code) AS project_name,
            {answer_columns}
        FROM `{RESPONSES_TABLE}` AS r
        LEFT JOIN `{PMS_TABLE}` AS p ON r.pm_id = p.pm_id
        LEFT JOIN `{PROJECTS_TABLE}` AS pr ON r.project_code = pr.project_code
        ORDER BY r.submitted_at DESC
    """)

    pm_keys = [question["key"] for question in PM_QUESTIONS]
    project_keys = [question["key"] for question in PROJECT_QUESTIONS]

    submissions = {}

    for row in rows:
        sid = row["submission_id"]

        if sid not in submissions:
            submissions[sid] = {
                "submission_id": sid,
                "pm_id": row["pm_id"],
                "pm_name": row["pm_name"],
                "email": row["email"],
                "submitted_at": str(row["submitted_at"]),
                "pm_responses": {key: row[key] for key in pm_keys},
                "project_responses": {},
            }

        project_entry = {"project_name": row["project_name"]}
        project_entry.update({key: row[key] for key in project_keys})

        submissions[sid]["project_responses"][row["project_code"]] = project_entry

    result = []

    for submission in submissions.values():
        submission["pm_responses"] = json.dumps(submission["pm_responses"])
        submission["project_responses"] = json.dumps(
            submission["project_responses"]
        )
        result.append(submission)

    return result
