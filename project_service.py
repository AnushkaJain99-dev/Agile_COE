
import database


def get_all_project_managers():
    """Return all available PMs."""

    return database.get_all_pms()


def get_project_manager(pm_id):
    """Return details of a selected PM."""

    if not pm_id:
        return None

    return database.get_pm_details(pm_id)


def get_projects_for_pm(pm_id):
    """Return all active projects assigned to a PM."""

    if not pm_id:
        return []

    return database.get_pm_projects(pm_id)


def get_pm_dashboard_data(pm_id):
    """
    Retrieve PM details and assigned projects together.
    This is the main function the Streamlit UI will use.
    """

    pm_details = get_project_manager(pm_id)

    if not pm_details:
        return None

    projects = get_projects_for_pm(pm_id)

    return {
        "pm_details": pm_details,
        "projects": projects,
        "project_count": len(projects)
    }
