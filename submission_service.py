
import database


def validate_submission(pm_responses, project_responses):
    """Validate the questionnaire before saving."""

    errors = []

    # Validate PM-level responses
    if not pm_responses.get("overall_workload"):
        errors.append("Please select your overall workload.")

    # cross_project_challenges is an optional text box

    if not pm_responses.get("leadership_support"):
        errors.append("Please specify whether leadership support is required.")

    # Validate project-level responses
    if not project_responses:
        errors.append("No project responses found.")

    for project_id, responses in project_responses.items():

        project_name = responses.get("project_name", project_id)

        required_fields = {
            "delivery_health": "Overall delivery health",
            "team_size": "Team size",
            "agile_ceremonies": "Agile ceremonies"
            # major_challenges is an optional text box
        }

        for field, label in required_fields.items():

            value = responses.get(field)

            if value is None or str(value).strip() == "":
                errors.append(
                    f"{project_name}: Please complete '{label}'."
                )

    return errors


def submit_questionnaire(pm_id, pm_responses, project_responses):
    """
    Validate and save the completed questionnaire.

    Returns:
        success (bool)
        submission_id (int or None)
        message (str)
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
