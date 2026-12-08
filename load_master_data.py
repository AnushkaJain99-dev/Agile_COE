"""
One-time loader: reads the Key details sheet from ProjectList - Copy.xlsx
and fills the BigQuery `pms` and `projects` tables.

Run it again whenever the Excel list changes. It replaces the contents of
`pms` and `projects` each time, so do not run it after people have started
adding data to those two tables.

Pre-requisites:
    gcloud auth application-default login
    pip install google-cloud-bigquery pandas openpyxl
"""

import pandas as pd
from google.cloud import bigquery


from config import DATASET, PROJECT_ID

EXCEL_FILE = "ProjectList - Copy.xlsx"
SHEET_NAME = "Key details"

PMS_TABLE = f"{PROJECT_ID}.{DATASET}.pms"
PROJECTS_TABLE = f"{PROJECT_ID}.{DATASET}.projects"


def clean(value):
    """Trim strings and turn empty or dash-only cells into None."""
    if pd.isna(value):
        return None
    text = str(value).strip()
    return None if text in ("", "-") else text


def parse_date(value):
    """Turn a text date like 15-May-2023 into '2023-05-15', or None."""
    text = clean(value)
    if text is None:
        return None
    parsed = pd.to_datetime(text, format="%d-%b-%Y", errors="coerce")
    return None if pd.isna(parsed) else parsed.date().isoformat()


def assign_pm_ids(pm_names, saved_ids):
    """Keep each PM's existing ID. New PMs get the next free number."""
    ids = {}
    used = [int(pm_id[2:]) for pm_id in saved_ids.values()]
    next_number = max(used, default=0) + 1

    for name in pm_names:
        if name in saved_ids:
            ids[name] = saved_ids[name]
        else:
            ids[name] = f"PM{next_number:04d}"
            next_number += 1

    return ids


def load_key_details(saved_emails, saved_ids):
    df = pd.read_excel(EXCEL_FILE, sheet_name=SHEET_NAME, engine="openpyxl")

    # Key details has one row per project, with the primary PM.
    df = df[df["Project Code"].notna() & df["Project Manager"].notna()]

    pm_names = sorted({clean(name) for name in df["Project Manager"]} - {None})
    pm_ids = assign_pm_ids(pm_names, saved_ids)

    pms = []
    for name in pm_names:
        pm_row = df[df["Project Manager"].map(clean) == name].iloc[0]
        pms.append({
            "pm_id": pm_ids[name],
            "pm_name": name,
            "pm_email": saved_emails.get(name),  # keep emails added earlier
            "vertical": clean(pm_row["Vertical"]),
        })

    projects = []
    for _, row in df.iterrows():
        projects.append({
            "project_code": clean(row["Project Code"]),
            "project_name": clean(row["Name"]),
            "customer_name": clean(row["Customer Name"]),
            "start_date": parse_date(row["Start Date"]),
            "end_date": parse_date(row["End Date"]),
            "status": clean(row["Status"]),
            "pm_id": pm_ids.get(clean(row["Project Manager"])),
            "skill": clean(row["Skill"]),
            "location": clean(row["Location"]),
        })

    return pms, projects


def replace_table(client, table_id, rows, schema):
    job_config = bigquery.LoadJobConfig(
        schema=schema,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )
    job = client.load_table_from_json(rows, table_id, job_config=job_config)
    job.result()
    print(f"Loaded {len(rows)} rows into {table_id}")


def main():
    client = bigquery.Client(project=PROJECT_ID)

    # Keep emails and PM IDs already saved in the pms table, so a rerun
    # doesn't wipe emails or break links to existing responses
    saved = list(client.query(
        f"SELECT pm_id, pm_name, pm_email FROM `{PMS_TABLE}`"
    ).result())

    saved_emails = {row.pm_name: row.pm_email for row in saved if row.pm_email}
    saved_ids = {row.pm_name: row.pm_id for row in saved}

    pms, projects = load_key_details(saved_emails, saved_ids)

    replace_table(client, PMS_TABLE, pms, [
        bigquery.SchemaField("pm_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("pm_name", "STRING"),
        bigquery.SchemaField("pm_email", "STRING"),
        bigquery.SchemaField("vertical", "STRING"),
    ])

    replace_table(client, PROJECTS_TABLE, projects, [
        bigquery.SchemaField("project_code", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("project_name", "STRING"),
        bigquery.SchemaField("customer_name", "STRING"),
        bigquery.SchemaField("start_date", "DATE"),
        bigquery.SchemaField("end_date", "DATE"),
        bigquery.SchemaField("status", "STRING"),
        bigquery.SchemaField("pm_id", "STRING"),
        bigquery.SchemaField("skill", "STRING"),
        bigquery.SchemaField("location", "STRING"),
    ])


if __name__ == "__main__":
    main()
