
import smtplib
import os

from email.message import EmailMessage


def generate_email_content(
    submission_id,
    pm_details,
    pm_responses,
    project_responses
):
    """Generate a readable assessment email."""

    content = f"""
AGILE COE ASSESSMENT SUBMISSION

Submission ID: {submission_id}

========================================
PROJECT MANAGER INFORMATION
========================================

PM Name: {pm_details.get('pm_name')}
PM ID: {pm_details.get('pm_id')}
Email: {pm_details.get('email')}
Vertical: {pm_details.get('vertical')}


========================================
PM-LEVEL ASSESSMENT
========================================
"""

    for question, answer in pm_responses.items():
        content += f"\n{question.replace('_', ' ').title()}: {answer}"

    content += "\n\n========================================\n"
    content += "PROJECT-LEVEL ASSESSMENTS\n"
    content += "========================================\n"

    for project_id, responses in project_responses.items():

        content += f"\n\nPROJECT: {responses.get('project_name', project_id)}"
        content += f"\nProject ID: {project_id}\n"

        for question, answer in responses.items():

            if question == "project_name":
                continue

            content += (
                f"\n{question.replace('_', ' ').title()}: {answer}"
            )

    content += "\n\n========================================\n"
    content += "END OF SUBMISSION\n"

    return content


def send_assessment_email(
    submission_id,
    pm_details,
    pm_responses,
    project_responses,
    admin_email
):
    """
    Generate and send the assessment email.

    SMTP configuration is read from environment variables.
    """

    email_content = generate_email_content(
        submission_id,
        pm_details,
        pm_responses,
        project_responses
    )

    # SMTP configuration
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))

    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")

    # Create email
    message = EmailMessage()

    message["Subject"] = (
        f"Agile COE Assessment - Submission #{submission_id}"
    )

    message["From"] = sender_email or "POC Assessment"
    message["To"] = admin_email

    message.set_content(email_content)

    # If SMTP credentials are not configured,
    # return the generated email for demonstration.
    if not sender_email or not sender_password:
        return (
            False,
            "Email generated, but SMTP credentials are not configured.",
            email_content
        )

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:

            server.starttls()

            server.login(sender_email, sender_password)

            server.send_message(message)

        return (
            True,
            "Assessment email sent successfully.",
            email_content
        )

    except Exception as e:

        return (
            False,
            f"Email sending failed: {str(e)}",
            email_content
        )
