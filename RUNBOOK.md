# PM Assessment: Runbook

Project: `gcp-cto-poc`, dataset `toolbox_bq_adk`, Cloud Run service `pm-assessment`, region `asia-south1`.

Run all commands in PowerShell from the `survey` folder.

---

## Which task needs what

| What changed | What to do | Redeploy? |
|---|---|---|
| Questions (`questions.py`) | Restart or redeploy the app. New columns are added automatically | Yes |
| App code (`app.py`, `database.py`, `submission_service.py`, `email_service.py`) | Redeploy | Yes |
| Key details Excel list (PMs or projects added or changed) | Run `load_master_data.py` | No |
| PM emails (CSV from manager) | Run `update_pm_emails.py` | No |
| One PM's email (manual) | `UPDATE` in BigQuery console | No |
| Test submissions to delete | `DELETE` in BigQuery console | No |
| Admin list (who sees the Admin tab) | Edit code, then redeploy (once sign-in is added) | Yes |

Data changes never need a redeploy, because the app reads BigQuery live (results are cached for up to 5 minutes).

---

## 1. First-time setup (already done, do not repeat)

Only needed on a new machine or new project.

```powershell
gcloud auth login
gcloud auth application-default login
gcloud config set project gcp-cto-poc
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com bigquery.googleapis.com
gcloud iam service-accounts create pm-assessment-app --display-name="PM Assessment app"
gcloud projects add-iam-policy-binding gcp-cto-poc --member="serviceAccount:pm-assessment-app@gcp-cto-poc.iam.gserviceaccount.com" --role="roles/bigquery.jobUser"
```

Also in the BigQuery console: dataset `toolbox_bq_adk` → Sharing → Permissions → add `pm-assessment-app@gcp-cto-poc.iam.gserviceaccount.com` as **BigQuery Data Editor**.

---

## 2. Deploy or redeploy the app

Run this every time app code or `questions.py` changes:

```powershell
gcloud run deploy pm-assessment --source . --region asia-south1 --no-allow-unauthenticated --service-account pm-assessment-app@gcp-cto-poc.iam.gserviceaccount.com
```

Only needed the first time, not on every redeploy. The permission carries over to new versions:

```powershell
gcloud run services add-iam-policy-binding pm-assessment --region asia-south1 --member="user:yashwanth.vedula@innovasolutions.com" --role="roles/run.invoker"
```

To check who can open the app:

```powershell
gcloud run services get-iam-policy pm-assessment --region asia-south1
```

---

## 3. Test the app locally (with the private Cloud Run service)

Because the service is private, a browser can't open the Cloud Run URL directly. Use the proxy, and leave the window open while you use it:

```powershell
gcloud run services proxy pm-assessment --region asia-south1 --port=8080
```

Then open http://localhost:8080.

To run the app on your own machine instead (uses the code in this folder):

```powershell
streamlit run app.py
```

---

## 4. Load or refresh PMs and projects

Run after the Key details Excel list changes. Close the Excel file first. Keeps existing PM IDs and emails.

```powershell
python load_master_data.py
```

---

## 5. Add PM emails

Put the manager's list in `pm_emails.csv` with the columns `pm_name,pm_email`. Names must match the table exactly.

Dry run first (changes nothing):

```powershell
python update_pm_emails.py pm_emails.csv
```

Then apply:

```powershell
python update_pm_emails.py pm_emails.csv --apply
```

To add one email by hand, use this in the BigQuery console:

```sql
UPDATE `gcp-cto-poc.toolbox_bq_adk.pms`
SET pm_email = 'name@innovasolutions.com'
WHERE pm_name = 'Exact Name As In Table'
```

---

## 6. Add a question

1. Edit `questions.py`. Add a new entry to `PM_QUESTIONS` (overall) or `PROJECT_QUESTIONS` (per project). Give it a unique `key`.
2. Redeploy (section 2). The `responses` column is added automatically when the app starts.
3. Check the new question on the form and submit a test.

Removing a question: remove it from `questions.py` and redeploy. The old column stays in BigQuery, which keeps old data. Do not reuse a removed key for a different question.

---

## 7. Test submissions and cleanup

Check the latest submissions:

```sql
SELECT * FROM `gcp-cto-poc.toolbox_bq_adk.responses`
ORDER BY submitted_at DESC
```

Delete one test submission (replace the ID):

```sql
DELETE FROM `gcp-cto-poc.toolbox_bq_adk.responses`
WHERE submission_id = 'PUT-SUBMISSION-ID-HERE'
```

Rows saved by the app after the load-job change can be deleted straight away. Rows written by the older streaming method may need to wait about 90 minutes first.

---

## 8. Who can do what

- **Deploy and redeploy**: anyone with Cloud Run deploy rights and permission to act as the `pm-assessment-app` service account.
- **Load data and update emails**: anyone with BigQuery Data Editor on `toolbox_bq_adk`, and the code folder.
- **PMs**: nothing. Until sign-in is added, the link must stay private.

---

## Open items

- Microsoft sign-in (waiting on IT for the app registration).
- Full PM email list from the manager.
- Remove the name dropdown and the Admin tab restriction once sign-in is in place.
- Delete the two old test rows from `responses` (submission `f241be92-21ac-4c04-a872-8ab1e7955427`).
- Delete the old `data` folder once BigQuery is confirmed working.
