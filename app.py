
import json
import os
import streamlit as st

import database
import project_service
import submission_service
import email_service


# Admin recipient for submission emails. Hidden from project managers.
# Override with the ADMIN_EMAIL environment variable if needed.
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "yashb@example.com")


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
    """Render a required dropdown question (Google Forms 'Choose')."""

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
# MAIN APPLICATION TABS
# --------------------------------------------------

assessment_tab, admin_tab = st.tabs([
    "PM Assessment",
    "Admin View"
])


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
                
            </div>
            """,
            unsafe_allow_html=True
        )

        # --------------------------------------------
        # PM SELECTION (identifies who is filling in)
        # --------------------------------------------

        with st.container(border=True):

            st.markdown("**Select your name**")

            selected_pm = st.selectbox(
                "Project Manager",
                options=pms,
                format_func=lambda pm: (
                    f"{pm['pm_name']} ({pm['pm_id']})"
                ),
                label_visibility="collapsed"
            )

        pm_id = selected_pm["pm_id"]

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
                # QUESTIONNAIRE FORM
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

                    with st.container(border=True):

                        overall_workload = choice_question(
                            "How would you describe your overall workload?",
                            ["", "Manageable", "High",
                             "Very High", "Unsustainable"],
                            key="overall_workload"
                        )

                    with st.container(border=True):

                        cross_project_challenges = optional_text_question(
                            "What are the common challenges across "
                            "your projects? (optional)",
                            key="cross_project_challenges"
                        )

                    with st.container(border=True):

                        leadership_support = choice_question(
                            "Do you require any leadership support?",
                            ["", "Yes", "No"],
                            key="leadership_support"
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

                            with st.container(border=True):

                                delivery_health = choice_question(
                                    "What is the overall delivery health?",
                                    ["", "Green", "Amber", "Red"],
                                    key=f"health_{project_id}"
                                )

                            with st.container(border=True):

                                team_size = st.number_input(
                                    "How many active team members are "
                                    "currently working on this project?",
                                    min_value=1,
                                    max_value=500,
                                    value=1,
                                    key=f"team_{project_id}"
                                )

                            with st.container(border=True):

                                agile_ceremonies = choice_question(
                                    "How regularly are Agile ceremonies "
                                    "conducted?",
                                    [
                                        "",
                                        "All ceremonies conducted regularly",
                                        "Most ceremonies conducted",
                                        "Some ceremonies conducted",
                                        "Ceremonies rarely conducted"
                                    ],
                                    key=f"ceremonies_{project_id}"
                                )

                            with st.container(border=True):

                                major_challenges = optional_text_question(
                                    "What are the major challenges in "
                                    "this project? (optional)",
                                    key=f"challenges_{project_id}"
                                )

                        project_widget_data[project_id] = {
                            "project_name": project["project_name"],
                            "delivery_health": delivery_health,
                            "team_size": team_size,
                            "agile_ceremonies": agile_ceremonies,
                            "major_challenges": major_challenges.strip()
                        }

                    # ====================================
                    # ADMIN EMAIL
                    # ====================================

                    submit_button = st.button(
                        "Submit",
                        type="primary"
                    )

                    # ====================================
                    # SUBMISSION PROCESSING
                    # ====================================

                    if submit_button:

                        pm_responses = {
                            "overall_workload": overall_workload,
                            "cross_project_challenges": (
                                cross_project_challenges.strip()
                            ),
                            "leadership_support": leadership_support
                        }

                        project_responses = project_widget_data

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

with admin_tab:

    display_admin_view()
