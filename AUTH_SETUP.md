# Sign-in setup (Microsoft Entra ID)

PMs sign in with their work Microsoft account. The app reads their verified email, finds their PM record in the `pms` table, and shows only their projects. Emails in `ADMIN_EMAILS` (in `config.py`) also see the Admin View tab.

The app stays closed until these settings exist. If the settings are missing, the app shows an error and nothing else.

---

## 1. What IT needs to do (send them this)

Register an app in Microsoft Entra ID:

- **Name:** PM Assessment
- **Account type:** single tenant (your company only)
- **Redirect URIs (Web):**
  - `http://localhost:8501/oauth2callback` (for testing on your laptop)
  - `https://pm-assessment-372035388837.asia-south1.run.app/oauth2callback` (the Cloud Run URL)
- **Permissions:** `openid`, `profile`, `email`
- **Client secret:** create one and send it through a secure channel, not email or chat.

IT should send back:
- **Application (client) ID**, goes in `client_id`
- **Directory (tenant) ID**, goes in the `server_metadata_url`
- **Client secret value** (send it straight away, it's only shown once), goes in `client_secret`
- **Client secret expiry date**, for reminders

We provide these ourselves, not IT:
- **`redirect_uri`**: the local URL for testing (`http://localhost:8501/oauth2callback`) and the Cloud Run URL with `/oauth2callback`. IT must register both as redirect URIs.
- **`cookie_secret`**: generated with `python -c "import secrets; print(secrets.token_urlsafe(32))"`.

To check the tenant ID in `server_metadata_url`, open that URL in a browser. It should show a page of JSON settings, not an error.

---

## 2. Create the local secrets file

Copy the template, then fill in the values from IT:

```powershell
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
```

Generate the cookie secret (run once, paste the result into `cookie_secret`):

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

`.streamlit\secrets.toml` holds secrets. Don't commit it, share it, or copy it into the Docker image. `.dockerignore` already excludes it.

---

## 3. Install the new Streamlit version

Sign-in needs Streamlit 1.42 or later:

```powershell
python -m pip install -r requirements.txt
```

Run this with the venv active.

---

## 4. Test on your laptop

```powershell
streamlit run app.py
```

Open http://localhost:8501 and sign in with your own work account. Your email must be in the `pms` table with `pm_email` filled in, or the app will say you aren't on the PM list.

Check that:
- Your projects show in the tabs.
- Sign-out works.
- The Admin View tab shows only if your email is in `ADMIN_EMAILS`.

---

## 5. Deploy with sign-in

Important: the Cloud Run service has to be reachable from a browser. Microsoft sign-in happens in the browser, so the private setting (`--no-allow-unauthenticated`) is no longer used. Access control moves into the app.

Once the settings are tested locally, put the secrets file into Cloud Run as a Secret Manager secret, and redeploy without the private flag. This is the step to confirm with you before running it, because it makes the URL reachable by anyone.

---

## 6. Things to watch

- **Email must match.** The email Microsoft returns has to match `pm_email` in the `pms` table (matching ignores capitals). Check this with a PM who has a secondary or alias address.
- **Client secret expires.** Entra secrets have an expiry date. Put a reminder in your calendar for before that date, then send IT for a new one.
- **Admin list is in `config.py`.** Changing it needs a redeploy.
