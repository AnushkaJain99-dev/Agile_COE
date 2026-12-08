"""
All questionnaire questions live in this file.

To add, change or remove a question, edit the lists below. Each question has:
    key       the name used to store the answer (must be unique in its list)
    title     the question text shown to the PM
    type      "choice" (dropdown), "text" (text box) or "number"
    required  True means the PM must answer it

Choice questions also need "options". Number questions also need "min",
"max" and "default".

Adding or removing a question also needs a matching change in the BigQuery
`responses` table (new column, or drop the column). See the README notes
in the chat for the exact steps.
"""


# Questions asked once per PM (shown above the project tabs)
PM_QUESTIONS = [
    {
        "key": "overall_workload",
        "title": "How would you describe your overall workload?",
        "type": "choice",
        "options": ["Manageable", "High", "Very High", "Unsustainable"],
        "required": True,
    },
    {
        "key": "cross_project_challenges",
        "title": "What are the common challenges across your projects? (optional)",
        "type": "text",
        "required": False,
    },
    {
        "key": "leadership_support",
        "title": "Do you require any leadership support?",
        "type": "choice",
        "options": ["Yes", "No"],
        "required": True,
    },
]


# Questions asked once for each project (one tab per project)
PROJECT_QUESTIONS = [
    {
        "key": "delivery_health",
        "title": "What is the overall delivery health?",
        "type": "choice",
        "options": ["Green", "Amber", "Red"],
        "required": True,
    },
    {
        "key": "team_size",
        "title": "How many active team members are currently working on this project?",
        "type": "number",
        "min": 1,
        "max": 500,
        "default": 1,
        "required": True,
    },
    {
        "key": "agile_ceremonies",
        "title": "How regularly are Agile ceremonies conducted?",
        "type": "choice",
        "options": [
            "All ceremonies conducted regularly",
            "Most ceremonies conducted",
            "Some ceremonies conducted",
            "Ceremonies rarely conducted",
        ],
        "required": True,
    },
    {
        "key": "major_challenges",
        "title": "What are the major challenges in this project? (optional)",
        "type": "text",
        "required": False,
    },
]


def response_columns():
    """Keys of every answer column stored in the responses table."""
    return (
        [question["key"] for question in PM_QUESTIONS]
        + [question["key"] for question in PROJECT_QUESTIONS]
    )
