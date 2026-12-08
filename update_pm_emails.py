"""
Bulk-update PM emails in the BigQuery `pms` table from a CSV file.

The CSV needs two columns:
    pm_name,pm_email
    Sneha Madanabhavi,Sneha.Madanabhavi@innovasolutions.com

Names must match the pms table exactly (check with the SELECT in the
console). Rows with a blank email are skipped.

Usage:
    python update_pm_emails.py pm_emails.csv           (dry run, changes nothing)
    python update_pm_emails.py pm_emails.csv --apply   (writes the emails)

Pre-requisites:
    gcloud auth application-default login
    pip install google-cloud-bigquery pandas
"""

import re
import sys

import pandas as pd
from google.cloud import bigquery


from config import DATASET, PROJECT_ID

PMS_TABLE = f"{PROJECT_ID}.{DATASET}.pms"
STAGING_TABLE = f"{PROJECT_ID}.{DATASET}.pm_email_staging"

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def read_csv(path):
    """Read the CSV and return (rows_to_update, problems)."""
    df = pd.read_csv(path, dtype=str).fillna("")
    df["pm_name"] = df["pm_name"].str.strip()
    df["pm_email"] = df["pm_email"].str.strip()

    # Skip rows with no name or no email
    df = df[(df["pm_name"] != "") & (df["pm_email"] != "")]

    problems = []

    for _, row in df[~df["pm_email"].str.match(EMAIL_PATTERN)].iterrows():
        problems.append(f"Invalid email for '{row['pm_name']}': {row['pm_email']}")

    for name in df[df.duplicated("pm_name", keep=False)]["pm_name"].unique():
        problems.append(f"Name appears more than once in the CSV: {name}")

    return df, problems


def main():
    if len(sys.argv) < 2:
        print("Usage: python update_pm_emails.py pm_emails.csv [--apply]")
        return

    csv_path = sys.argv[1]
    apply_changes = "--apply" in sys.argv

    df, problems = read_csv(csv_path)
    client = bigquery.Client(project=PROJECT_ID)

    table_names = {
        row.pm_name
        for row in client.query(f"SELECT pm_name FROM `{PMS_TABLE}`").result()
    }

    matched = df[df["pm_name"].isin(table_names)]
    not_found = df[~df["pm_name"].isin(table_names)]

    print(f"CSV rows with an email: {len(df)}")
    print(f"Names found in the pms table: {len(matched)}")
    print(f"Names NOT found in the pms table: {len(not_found)}")

    for name in not_found["pm_name"]:
        print(f"  not found: {name}")

    if problems:
        print("\nProblems in the CSV:")
        for problem in problems:
            print(f"  {problem}")

    if not apply_changes:
        print("\nDry run. Nothing was changed. Run again with --apply to write.")
        return

    if problems:
        print("\nFix the problems above first. Nothing was changed.")
        return

    if matched.empty:
        print("\nNo matching names. Nothing was changed.")
        return

    # Load the matched rows into a staging table, then update pms from it
    job_config = bigquery.LoadJobConfig(
        schema=[
            bigquery.SchemaField("pm_name", "STRING"),
            bigquery.SchemaField("pm_email", "STRING"),
        ],
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )
    rows = matched[["pm_name", "pm_email"]].to_dict(orient="records")
    client.load_table_from_json(rows, STAGING_TABLE, job_config=job_config).result()

    update = client.query(f"""
        UPDATE `{PMS_TABLE}` AS p
        SET p.pm_email = s.pm_email
        FROM `{STAGING_TABLE}` AS s
        WHERE p.pm_name = s.pm_name
    """)
    update.result()

    client.delete_table(STAGING_TABLE, not_found_ok=True)

    print(f"\nUpdated {update.num_dml_affected_rows} PM rows in pms.")


if __name__ == "__main__":
    main()
