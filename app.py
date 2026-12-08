
import json
import streamlit as st

import database
import project_service
import submission_service
import email_service
from config import ADMIN_EMAIL, ADMIN_EMAILS
from questions import PM_QUESTIONS, PROJECT_QUESTIONS


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Agile COE Assessment",
    page_icon="📋",
    layout="centered"
)


# --------------------------------------------------
# GOOGLE FORMS STYLE
# --------------------------------------------------

GOOGLE_FORMS_CSS = """
<style>
    /* Page background */
    .stApp {
        background-color: #f0ebf8;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 720px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    /* Force readable dark text on the light form */
    .stApp, .stApp p, .stApp label, .stApp h1,
    .stApp h2, .stApp h3, .stApp h4, .stApp span {
        color: #202124;
    }

    /* Every bordered container becomes a white question card */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff;
        border: 1px solid #dadce0 !important;
        border-radius: 8px !important;
        box-shadow: 0 1px 2px rgba(60, 64, 67, 0.3);
        padding: 0.5rem 0.75rem;
        margin-bottom: 0.75rem;
    }

    /* Header banner */
    .gf-header {
        background-color: #ffffff;
        border: 1px solid #dadce0;
        border-top: 10px solid #673ab7;
        border-radius: 8px;
        padding: 1.5rem 1.5rem 1rem 1.5rem;
        margin-bottom: 0.75rem;
    }

    .gf-header h1 {
        font-size: 2rem;
        font-weight: 400;
        margin: 0 0 0.5rem 0;
    }

    .gf-header p {
        font-size: 0.95rem;
        color: #5f6368 !important;
        margin: 0;
    }

    /* Section headings */
    .gf-section-title {
        font-size: 1.25rem;
        font-weight: 500;
        color: #673ab7 !important;
        margin: 0.5rem 0 0.25rem 0;
    }

    .gf-section-desc {
        font-size: 0.9rem;
        color: #5f6368 !important;
        margin-bottom: 0.5rem;
    }

    /* Question titles */
    div[data-testid="stWidgetLabel"] p,
    div[data-testid="stMarkdownContainer"] p strong {
        font-size: 1rem;
        font-weight: 500;
        color: #202124 !important;
    }

    /* ----------------------------------------------
       ANSWER BOXES (text, text area, number input)
       White background, underline style
       ---------------------------------------------- */
    [data-testid="stTextArea"] div,
    [data-testid="stTextInput"] div,
    [data-testid="stNumberInput"] div,
    [data-testid="stTextArea"] textarea,
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input {
        background-color: #ffffff !important;
        color: #202124 !important;
    }

    [data-testid="stTextArea"] textarea,
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input {
        border: none !important;
        box-shadow: none !important;
    }

    [data-testid="stTextArea"] div[data-baseweb="textarea"],
    [data-testid="stTextInput"] div[data-baseweb="input"],
    [data-testid="stNumberInput"] div[data-baseweb="input"] {
        border: none !important;
        border-bottom: 1px solid #80868b !important;
        border-radius: 0 !important;
    }

    /* ----------------------------------------------
       DROPDOWNS
       ---------------------------------------------- */
    [data-testid="stSelectbox"] div[role="group"] {
        background-color: #ffffff !important;
        border: none !important;
        border-bottom: 1px solid #80868b !important;
        border-radius: 0 !important;
    }

    [data-testid="stSelectbox"] div[role="group"] *,
    [data-testid="stSelectbox"] input {
        color: #202124 !important;
        background-color: transparent !important;
    }

    /* Dropdown menu that opens below the box */
    div:has(> [role="listbox"]),
    [role="listbox"],
    [role="option"] {
        background-color: #ffffff !important;
        color: #202124 !important;
    }

    [role="option"]:hover,
    [role="option"][aria-selected="true"] {
        background-color: #ede7f6 !important;
    }

    /* Focus underline in purple */
    [data-testid="stTextArea"] div[data-baseweb="textarea"]:focus-within,
    [data-testid="stTextInput"] div[data-baseweb="input"]:focus-within,
    [data-testid="stNumberInput"] div[data-baseweb="input"]:focus-within,
    [data-testid="stSelectbox"] div[role="group"]:focus-within {
        border-bottom: 2px solid #673ab7 !important;
    }

    /* ----------------------------------------------
       PROJECT TABS
       ---------------------------------------------- */
    button[data-baseweb="tab"] {
        color: #5f6368 !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #673ab7 !important;
    }

    div[data-baseweb="tab-highlight"] {
        background-color: #673ab7 !important;
    }

    div[data-baseweb="tab-border"] {
        background-color: #dadce0 !important;
    }

    /* Admin view: submission headers and JSON blocks */
    [data-testid="stExpander"] {
        background-color: #ffffff;
        border: 1px solid #dadce0 !important;
        border-radius: 8px !important;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary *,
    [data-testid="stExpander"] summary p {
        color: #202124 !important;
        background-color: #ffffff !important;
    }

    [data-testid="stJson"],
    [data-testid="stJson"] * {
        background-color: #f8f9fa !important;
        color: #202124 !important;
    }

    /* Alert boxes (validation messages): light background, dark text */
    [data-testid="stAlert"] {
        background-color: #ffffff !important;
        border: 1px solid #dadce0 !important;
        border-radius: 8px !important;
    }

    [data-testid="stAlert"] * {
        background-color: transparent !important;
    }

    [data-testid="stAlert"] *,
    [data-testid="stAlert"] p {
        color: #202124 !important;
    }

    /* Submit button: purple, left aligned like Google Forms */
    .stButton > button[kind="primary"] {
        background-color: #673ab7;
        color: #ffffff;
        border: none;
        border-radius: 4px;
        padding: 0.5rem 1.5rem;
        font-weight: 500;
    }

    .stButton > button[kind="primary"]:hover {
        background-color: #5e35b1;
        color: #ffffff;
    }
</style>
"""

st.markdown(GOOGLE_FORMS_CSS, unsafe_allow_html=True)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

database.initialize_database()


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def choice_question(title, options, key):
    """Render a dropdown question (Google Forms 'Choose')."""

    st.markdown(f"**{title}**")

    return st.selectbox(
        title,
        options,
        key=key,
        format_func=lambda option: option or "Choose",
        label_visibility="collapsed"
    )


def optional_text_question(title, key, placeholder="Your answer (optional)"):
    """Render an optional text box question. Empty answers are allowed."""

    st.markdown(f"**{title}**")

    return st.text_area(
        title,
        key=key,
        placeholder=placeholder,
        height=90,
        label_visibility="collapsed"
    )


def render_question(question, key_suffix=""):
    """Draw one question from questions.py and return the answer."""

    title = question["title"]
    key = question["key"] + key_suffix

    if question["type"] == "choice":
        return choice_question(title, [""] + question["options"], key)

    if question["type"] == "text":
        return optional_text_question(title, key)

    if question["type"] == "number":
        return st.number_input(
            title,
            min_value=question["min"],
            max_value=question["max"],
            value=question["default"],
            key=key
        )

    raise ValueError(f"Unknown question type: {question['type']}")


def clean_answers(answers):
    """Trim spaces from text answers. Other answers are kept as they are."""

    return {
        key: value.strip() if isinstance(value, str) else value
        for key, value in answers.items()
    }


def display_admin_view():

    st.subheader("Admin - Submitted Assessments")

    submissions = submission_service.get_submission_history()

    if not submissions:
        st.info("No questionnaire submissions available yet.")
        return

    st.write(f"Total submissions: **{len(submissions)}**")

    for submission in submissions:

        title = (
            f"Submission #{submission['submission_id']} | "
            f"{submission['pm_name']} | "
            f"{submission['submitted_at']}"
        )

        with st.expander(title):

            st.write("**PM Information**")

            st.write(f"PM Name: {submission['pm_name']}")
            st.write(f"PM ID: {submission['pm_id']}")
            st.write(f"Email: {submission['email']}")

            st.divider()

            st.write("**PM-Level Responses**")

            pm_responses = json.loads(
                submission["pm_responses"]
            )

            st.json(pm_responses)

            st.divider()

            st.write("**Project-Level Responses**")

            project_responses = json.loads(
                submission["project_responses"]
            )

            for project_id, responses in project_responses.items():

                st.write(
                    f"**{responses.get('project_name', project_id)}**"
                )

                st.json(responses)


# --------------------------------------------------
# SIGN-IN (Microsoft Entra ID)
# Fails closed: no sign-in settings, no access.
# --------------------------------------------------

if "auth" not in st.secrets:
    st.error(
        "Sign-in is not configured yet. The app owner needs to add the "
        "Microsoft sign-in settings."
    )
    st.stop()

if not st.user.is_logged_in:

    st.markdown("### Sign in with your work Microsoft account")

    st.button(
        "Sign in with Microsoft",
        type="primary",
        on_click=st.login,
        args=("microsoft",)
    )

    st.stop()

user_email = (st.user.email or "").strip().lower()
is_admin = user_email in {email.lower() for email in ADMIN_EMAILS}
current_pm = database.get_pm_by_email(user_email)

with st.sidebar:
    st.caption(f"Signed in as {user_email}")
    st.button("Sign out", on_click=st.logout)

if current_pm is None:
    st.error(
        f"{user_email} is not in the project manager list. "
        "Ask the assessment owner to add your email."
    )
    st.stop()


# --------------------------------------------------
# MAIN APPLICATION TABS
# Admin View only appears for emails in ADMIN_EMAILS
# --------------------------------------------------

if is_admin:
    assessment_tab, admin_tab = st.tabs([
        "PM Assessment",
        "Admin View"
    ])
else:
    assessment_tab = st.container()
    admin_tab = None


# ==================================================
# PM ASSESSMENT
# ==================================================

with assessment_tab:

    pms = project_service.get_all_project_managers()

    if not pms:
        st.error("No project managers found.")
    else:

        # --------------------------------------------
        # FORM HEADER
        # --------------------------------------------

        st.markdown(
            """
            <div class="gf-header">
                <h1>Agile COE - Project Assessment</h1>
                <p>Project Manager Questionnaire. Dropdown questions are
                required; text questions marked optional can be skipped.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # The PM is identified by their signed-in email (no dropdown)
        pm_id = current_pm["pm_id"]

        dashboard = project_service.get_pm_dashboard_data(pm_id)

        if dashboard:

            pm_details = dashboard["pm_details"]
            projects = dashboard["projects"]

            with st.container(border=True):

                st.markdown(
                    f"**{pm_details['pm_name']}**  \n"
                    f"{pm_details['email']} · "
                    f"{pm_details.get('vertical') or 'No vertical'}"
                )

                st.caption(
                    f"Active projects: {dashboard['project_count']}"
                )

            if not projects:

                st.warning(
                    "This PM does not have any active projects."
                )

            else:

                # ----------------------------------------
                # QUESTIONNAIRE (questions come from questions.py)
                # ----------------------------------------

                # Plain container (not st.form), so every answer change
                # reruns the page and clears old validation messages.
                with st.container():

                    # ====================================
                    # PM-LEVEL QUESTIONS
                    # ====================================

                    st.markdown(
                        '<div class="gf-section-title">'
                        'Overall Assessment</div>',
                        unsafe_allow_html=True
                    )

                    pm_answers = {}

                    for question in PM_QUESTIONS:

                        with st.container(border=True):

                            pm_answers[question["key"]] = render_question(
                                question
                            )

                    # ====================================
                    # PROJECT-LEVEL QUESTIONS (one tab each)
                    # ====================================

                    st.markdown(
                        '<div class="gf-section-title">'
                        'Project-Level Assessment</div>',
                        unsafe_allow_html=True
                    )

                    project_tabs = st.tabs([
                        project["project_name"]
                        for project in projects
                    ])

                    project_widget_data = {}

                    for index, project in enumerate(projects):

                        project_id = project["project_id"]

                        with project_tabs[index]:

                            st.markdown(
                                f'<div class="gf-section-desc">'
                                f'{project.get("project_description") or ""}'
                                f'</div>',
                                unsafe_allow_html=True
                            )

                            answers = {"project_name": project["project_name"]}

                            for question in PROJECT_QUESTIONS:

                                with st.container(border=True):

                                    answers[question["key"]] = render_question(
                                        question,
                                        key_suffix=f"_{project_id}"
                                    )

                        project_widget_data[project_id] = answers

                    # ====================================
                    # SUBMIT
                    # ====================================

                    submit_button = st.button(
                        "Submit",
                        type="primary"
                    )

                    if submit_button:

                        pm_responses = clean_answers(pm_answers)

                        project_responses = {
                            project_id: clean_answers(answers)
                            for project_id, answers in project_widget_data.items()
                        }

                        success, submission_id, message = (
                            submission_service.submit_questionnaire(
                                pm_id,
                                pm_responses,
                                project_responses
                            )
                        )

                        if success:

                            st.success(message)

                            # Send the notification email silently.
                            email_service.send_assessment_email(
                                submission_id,
                                pm_details,
                                pm_responses,
                                project_responses,
                                ADMIN_EMAIL
                            )

                        else:

                            if isinstance(message, list):
                                for error in message:
                                    st.error(error)
                            else:
                                st.error(message)


# ==================================================
# ADMIN VIEW
# ==================================================

if admin_tab is not None:
    with admin_tab:
        display_admin_view()
