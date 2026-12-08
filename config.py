"""
Settings for the PM assessment app.

Change values here instead of inside the code files.
The questions themselves are in questions.py.
"""

import os


# --------------------------------------------------
# BIGQUERY
# --------------------------------------------------

PROJECT_ID = "gcp-cto-poc"
DATASET = "toolbox_bq_adk"


# --------------------------------------------------
# CACHING
# --------------------------------------------------

# Reads from BigQuery are cached for this many seconds.
CACHE_TTL_SECONDS = 300


# --------------------------------------------------
# EMAIL
# --------------------------------------------------

# Recipient for the notification email after each submission.
# The ADMIN_EMAIL environment variable overrides this if it's set.
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "yashb@example.com")


# --------------------------------------------------
# ADMIN ACCESS
# --------------------------------------------------

# People allowed to see the Admin View tab. Empty list = nobody.
# Not enforced until sign-in is added, so until then anyone who can
# open the app can see the tab.
ADMIN_EMAILS = [
    "Sneha.Madanabhavi@innovasolutions.com",
]
