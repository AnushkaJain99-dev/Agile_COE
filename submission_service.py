
import database
from questions import PM_QUESTIONS, PROJECT_QUESTIONS


def is_blank(value):
    return value is None or str(value).strip() == ""


def validate_submission(pm_responses, project_responses):
    """Validate the questionnaire before saving, using questions.py."""

    errors = []

    # PM-level required questions
    for question in PM_QUESTIONS:
        if question["required"] and is_blank(pm_responses.get(question["key"])):
            errors.append(f"Please answer: {question['title']}")

    # Project-level required questions
    if not project_responses:
        errors.append("No project responses found.")

    for project_id, responses in project_responses.items():

        project_name = responses.get("project_name", project_id)

        for question in PROJECT_QUESTIONS:
            if question["required"] and is_blank(responses.get(question["key"])):
                errors.append(
                    f"{project_name}: Please answer '{question['title']}'"
                )

    return errors


def submit_questionnaire(pm_id, pm_responses, project_responses):
    """
    Validate and save the completed questionnaire.

    Returns:
        success (bool)
        submission_id (str or None)
        message (str or list of errors)
    """

    if not pm_id:
        return False, None, "PM information is missing."

    if not database.get_pm_details(pm_id):
        return False, None, "Invalid PM selected."

    errors = validate_submission(
        pm_responses,
        project_responses
    )

    if errors:
        return False, None, errors

    try:
        submission_id = database.save_submission(
            pm_id,
            pm_responses,
            project_responses
        )

        return (
            True,
            submission_id,
            "Questionnaire submitted successfully."
        )

    except Exception as e:
        return (
            False,
            None,
            f"Error saving submission: {str(e)}"
        )


def get_submission_history():
    """Retrieve all previously submitted questionnaires."""

    submissions = database.get_all_submissions()

    return submissions
