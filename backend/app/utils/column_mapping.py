"""
Column Mapping Utility for Record Update Requests

This module provides comprehensive mapping between user-friendly CSV column names
and database column names. It handles:
- Case insensitivity
- Common variations of column names
- SharePoint list naming conventions vs database conventions

All mappings are bidirectional - you can get DB column from friendly name and vice versa.
"""

# ============================================================
# ACTIVITIES CENTRAL REPOSITORY COLUMN MAPPING
# ============================================================
# Key: user-friendly name (what user puts in CSV header)
# Value: database column name

ACTIVITY_COLUMN_MAP = {
    # ID columns - any of these map to the same thing
    "id": "id",
    "activity id": "id",
    "line_number": "line_number",
    "line number": "line_number",
    "title": "line_number",  # SharePoint Title field
    
    # Process columns
    "process": "activity_type",
    "process (level 2)": "activity_type",
    "activity_type": "activity_type",
    "activity type": "activity_type",
    "subprocess": "sub_activity",
    "sub process": "sub_activity",
    "sub process (level 3)": "sub_activity",
    "sub_activity": "sub_activity",
    "activity details": "activity_description",
    "activity details (level 4)": "activity_description",
    "activity_description": "activity_description",
    "description": "activity_description",
    
    # Site & Location columns
    "site id": "site_code",
    "site_code": "site_code",
    "entity id": "site_code",
    "entityid": "site_code",
    "site": "site_name",
    "site_name": "site_name",
    "site name": "site_name",
    "activity location": "activity_location",
    "activitylocation": "activity_location",
    "activity_location": "activity_location",
    "location": "activity_location",
    "region": "region",
    "segment": "segment",
    
    # Controller columns
    "controller name": "controller_name",
    "controller_name": "controller_name",
    "controller email": "controller_email",
    "controller_email": "controller_email",
    
    # Classification columns
    "fin statement category": "fin_statement_category",
    "fin_statement_category": "fin_statement_category",
    "financial statement category": "fin_statement_category",
    "normalized activity name": "normalized_activity_name",
    "normalized_activity_name": "normalized_activity_name",
    "purpose": "purpose",
    "system application": "system_application",
    "system_application": "system_application",
    "north star": "north_star",
    "north_star": "north_star",
    "northstar": "north_star",
    "gfa fsc": "gfa_fsc",
    "gfa_fsc": "gfa_fsc",
    
    # Time/KPI columns
    "frequency": "frequency",
    "month": "month",
    "working days needed": "working_days_needed",
    "working_days_needed": "working_days_needed",
    "work day kpi": "workday_kpi",
    "workday kpi": "workday_kpi",
    "workday_kpi": "workday_kpi",
    "time kpi": "time_kpi",
    "time_kpi": "time_kpi",
    "week": "week",
    "total estimated time": "total_estimated_time",
    "total estimated time in minutes": "total_estimated_time",
    "total_estimated_time": "total_estimated_time",
    "est time": "est_time",
    "est time in hr as per frequency": "est_time",
    "est_time": "est_time",
    "s.no.": "sequential_number",
    "sno": "sequential_number",
    "sequential number": "sequential_number",
    "sequential_number": "sequential_number",
    
    # Owner columns
    "activity current owner": "first_owner",
    "current owner": "first_owner",
    "first_owner": "first_owner",
    "first owner": "first_owner",
    "owner": "first_owner",
    "activity owner email": "first_owner_email",
    "owner email": "first_owner_email",
    "first_owner_email": "first_owner_email",
    "employee id": "employee_id",
    "employee_id": "employee_id",
    "second owner": "second_owner",
    "second_owner": "second_owner",
    "second owner email": "second_owner_email",
    "second_owner_email": "second_owner_email",
    "crm id": "crm_id",
    "crm_id": "crm_id",
    "crm name": "crm_name",
    "crm_name": "crm_name",
    "crm": "crm_name",
    "responsible id": "responsible_id",
    "responsible_id": "responsible_id",
    "responsible name": "responsible_name",
    "responsible_name": "responsible_name",
    "responsible": "responsible_name",
    "activity current team owner": "current_team_owner",
    "current team owner": "current_team_owner",
    "current team": "current_team_owner",
    "current_team_owner": "current_team_owner",
    
    # Control & SOP columns
    "control id": "control_id",
    "control_id": "control_id",
    "sop link": "sop_link",
    "sop_link": "sop_link",
    "sop": "sop_exist",
    "sop exist": "sop_exist",
    "sop_exist": "sop_exist",
    
    # Status columns
    "status": "status",
    "in transition scope": "in_transition_scope",
    "in_transition_scope": "in_transition_scope",
    "in optimization scope": "in_optimization_scope",
    "in_optimization_scope": "in_optimization_scope",
    
    # Boolean flags
    "in month end check list scope": "is_month_end",
    "in month end checklist scope": "is_month_end",
    "is_month_end": "is_month_end",
    "month end checklist": "is_month_end",
    "mec scope": "is_month_end",
}


# ============================================================
# WORK TRANSITION COLUMN MAPPING
# ============================================================
WORK_TRANSITION_COLUMN_MAP = {
    # ID columns
    "id": "id",
    "line_number": "line_number",
    "line number": "line_number",
    "title": "line_number",
    
    # Site columns
    "site_code": "site_code",
    "site code": "site_code",
    "entity id": "site_code",
    "site_name": "site_name",
    "site name": "site_name",
    "site": "site_name",
    "region": "region",
    "segment": "segment",
    
    # Process columns
    "activity_type": "activity_type",
    "activity type": "activity_type",
    "process": "activity_type",
    "process (level 2)": "activity_type",
    "sub_activity": "sub_activity",
    "sub activity": "sub_activity",
    "subprocess": "sub_activity",
    "sub process (level 3)": "sub_activity",
    "activity_description": "activity_description",
    "activity description": "activity_description",
    "description": "activity_description",
    "activity details": "activity_description",
    
    # Owner columns
    "from_owner": "from_owner",
    "from owner": "from_owner",
    "current owner": "from_owner",
    "current_owner": "from_owner",
    "from_owner_email": "from_owner_email",
    "from owner email": "from_owner_email",
    "current owner email": "from_owner_email",
    "to_owner": "to_owner",
    "to owner": "to_owner",
    "future owner": "to_owner",
    "future_owner": "to_owner",
    "to_owner_email": "to_owner_email",
    "to owner email": "to_owner_email",
    "future owner email": "to_owner_email",
    "future team": "future_team",
    "future_team": "future_team",
    "activity future team": "future_team",
    "current team": "current_team",
    "current_team": "current_team",
    
    # SOP columns
    "sop_status": "sop_status",
    "sop status": "sop_status",
    "sop_link": "sop_link",
    "sop link": "sop_link",
    "sop_approver": "sop_approver",
    "sop approver": "sop_approver",
    "sop approver id": "sop_approver_id",
    "sop_approver_id": "sop_approver_id",
    
    # Phase columns
    "cross_training_status": "cross_training_status",
    "cross training status": "cross_training_status",
    "cross training": "cross_training_status",
    "guided_status": "guided_status",
    "guided status": "guided_status",
    "guided": "guided_status",
    "unguided_status": "unguided_status",
    "unguided status": "unguided_status",
    "unguided": "unguided_status",
    "phase_status": "phase_status",
    "phase status": "phase_status",
    
    # Project columns
    "project_id": "project_id",
    "project id": "project_id",
    "project": "project_id",
    "sprint": "sprint",
    
    # Status
    "is_active": "is_active",
    "is active": "is_active",
    "active": "is_active",
}


# ============================================================
# EMPLOYEE COLUMN MAPPING
# ============================================================
EMPLOYEE_COLUMN_MAP = {
    "id": "id",
    "employee_number": "employee_number",
    "employee number": "employee_number",
    "emp number": "employee_number",
    "emp_number": "employee_number",
    "title": "employee_number",
    "employee_name": "employee_name",
    "employee name": "employee_name",
    "name": "employee_name",
    "employee_email": "employee_email",
    "employee email": "employee_email",
    "email": "employee_email",
    "user_type": "user_type",
    "user type": "user_type",
    "type of user": "user_type",
    "role": "user_type",
    "location": "location",
    "employee location": "location",
    "manager_email": "manager_email",
    "manager email": "manager_email",
    "manager": "manager_email",
    "is_active": "is_active",
    "is active": "is_active",
    "active": "is_active",
    "status": "is_active",
}


# ============================================================
# SITE COLUMN MAPPING
# ============================================================
SITE_COLUMN_MAP = {
    "id": "id",
    "site_code": "site_code",
    "site code": "site_code",
    "entity id": "site_code",
    "entity_id": "site_code",
    "title": "site_code",
    "site_name": "site_name",
    "site name": "site_name",
    "site": "site",
    "site number": "site",
    "sector": "sector",
    "segment": "segment",
    "division": "division",
    "region": "region",
    "zone": "zone",
    "country": "country",
    "location": "location",
    "controller_id": "controller_id",
    "controller id": "controller_id",
    "controller_name": "controller_name",
    "controller name": "controller_name",
    "controller": "controller_name",
    "site_controller_email": "site_controller_email",
    "controller email": "site_controller_email",
    "controller_email": "site_controller_email",
    "tm_email": "tm_email",
    "tm email": "tm_email",
    "transition manager": "tm_email",
    "pm_email": "pm_email",
    "pm email": "pm_email",
    "project manager": "pm_email",
    "is_active": "is_active",
    "active": "is_active",
}


# ============================================================
# PROJECT COLUMN MAPPING
# ============================================================
PROJECT_COLUMN_MAP = {
    "id": "id",
    "project_code": "project_code",
    "project code": "project_code",
    "project id": "project_code",
    "project_id": "project_code",
    "title": "project_code",
    "project_name": "project_name",
    "project name": "project_name",
    "name": "project_name",
    "project_description": "project_description",
    "project description": "project_description",
    "description": "project_description",
    "project_type": "project_type",
    "project type": "project_type",
    "type": "project_type",
    "project_location": "project_location",
    "project location": "project_location",
    "location": "project_location",
    "project_manager_email": "project_manager_email",
    "project manager email": "project_manager_email",
    "project manager": "project_manager_email",
    "pm email": "project_manager_email",
    "project_manager_id": "project_manager_id",
    "project manager id": "project_manager_id",
    "transition_manager": "transition_manager",
    "transition manager": "transition_manager",
    "tm": "transition_manager",
    "transition_manager_id": "transition_manager_id",
    "transition manager id": "transition_manager_id",
    "tm id": "transition_manager_id",
    "status": "status",
    "is_active": "is_active",
    "active": "is_active",
}


# ============================================================
# CONTROL COLUMN MAPPING
# ============================================================
CONTROL_COLUMN_MAP = {
    "id": "id",
    "control_number": "control_number",
    "control number": "control_number",
    "control id": "control_number",
    "control_id": "control_number",
    "title": "control_number",
    "control_name": "control_name",
    "control name": "control_name",
    "name": "control_name",
    "control_description": "control_description",
    "control description": "control_description",
    "description": "control_description",
    "process": "process",
    "control_type": "control_type",
    "control type": "control_type",
    "type": "control_type",
    "frequency": "frequency",
    "north_star_ownership": "north_star_ownership",
    "north star ownership": "north_star_ownership",
    "north star": "north_star_ownership",
    "arcs_related": "arcs_related",
    "arcs related": "arcs_related",
    "arcs": "arcs_related",
    "status": "status",
    "is_active": "is_active",
    "active": "is_active",
}


# ============================================================
# COMBINED MAPPING BY ENTITY TYPE
# ============================================================
ENTITY_COLUMN_MAPS = {
    "central-repository": ACTIVITY_COLUMN_MAP,
    "work-transition": WORK_TRANSITION_COLUMN_MAP,
    "employee": EMPLOYEE_COLUMN_MAP,
    "site": SITE_COLUMN_MAP,
    "project": PROJECT_COLUMN_MAP,
    "control": CONTROL_COLUMN_MAP,
}


def normalize_csv_row(row: dict, entity_type: str) -> dict:
    """
    Normalize a CSV row by mapping user-friendly column names to database column names.
    
    Args:
        row: Dictionary with CSV column names as keys
        entity_type: One of 'central-repository', 'work-transition', 'employee', 'site', 'project', 'control'
    
    Returns:
        Dictionary with database column names as keys
    """
    column_map = ENTITY_COLUMN_MAPS.get(entity_type, {})
    normalized = {}
    
    for csv_col, value in row.items():
        if csv_col is None:
            continue
        # Normalize the CSV column name: lowercase, strip whitespace
        csv_col_normalized = csv_col.strip().lower()
        
        # Look up the database column name
        db_col = column_map.get(csv_col_normalized, csv_col_normalized)
        
        # Store with database column name
        normalized[db_col] = value
    
    return normalized


def get_expected_columns(entity_type: str, request_type: str) -> list:
    """
    Get the list of expected CSV columns for a given entity and request type.
    Returns user-friendly column names that users should put in their CSV headers.
    
    Args:
        entity_type: The entity being updated
        request_type: The type of update request
    
    Returns:
        List of user-friendly column names
    """
    # Define what columns are needed for each request type
    # These are the USER-FRIENDLY names that will be shown in the UI
    
    request_columns = {
        "central-repository": {
            "Region": ["ID", "Region"],
            "Activity Location": ["ID", "Activity Location"],
            "Segment": ["ID", "Segment"],
            "Site ID": ["ID", "Site ID", "Site Name"],
            "CRM": ["ID", "CRM ID", "CRM Name"],
            "Current Owner": ["ID", "Employee ID", "Current Owner", "Owner Email"],
            "Responsible": ["ID", "Responsible ID", "Responsible Name"],
            "Current Team": ["ID", "Current Team"],
            "Process and Subprocess": ["ID", "Process", "Subprocess"],
            "Process": ["ID", "Process"],
            "Subprocess": ["ID", "Subprocess"],
            "WorkDay KPI": ["ID", "Work Day KPI"],
            "In Month End Check List": ["ID", "In Month End Check List Scope"],
            "Sequential Number": ["ID", "S.No."],
            "Update Fin Category": ["ID", "Fin Statement Category"],
            "Control": ["ID", "Control ID"],
            "North Star": ["ID", "North Star"],
            "SOP Exist": ["ID", "SOP"],
            "SOP Link": ["ID", "SOP Link"],
            "In Work Transition": ["ID", "In Transition Scope"],
            "New Activities": ["Site ID", "Process", "Subprocess", "Activity Details", "Frequency", "Current Owner", "Owner Email", "Region"],
        },
        "work-transition": {
            "Update Activity Location": ["ID", "Activity Location"],
            "Process Assignment": ["ID", "Process", "Subprocess"],
            "Process": ["ID", "Process"],
            "Subprocess": ["ID", "Subprocess"],
            "Project": ["ID", "Project ID"],
            "SOP Status": ["ID", "SOP Status"],
            "SOP Link": ["ID", "SOP Link"],
            "Future Owner": ["ID", "Future Owner", "Future Owner Email"],
            "Activity Future Team": ["ID", "Future Team"],
            "SOP Approver": ["ID", "SOP Approver", "SOP Approver ID"],
            "Current Owner": ["ID", "Current Owner", "Current Owner Email"],
            "Current Team": ["ID", "Current Team"],
            "Cross Training Phase": ["ID", "Cross Training Status"],
            "Guided Phase": ["ID", "Guided Status"],
            "Unguided Phase": ["ID", "Unguided Status"],
            "Sprint": ["ID", "Sprint"],
        },
        "employee": {
            "Employee Number": ["ID", "Employee Number"],
            "Employee Name": ["ID", "Employee Name"],
            "Employee Email": ["ID", "Employee Email"],
            "Type of User": ["ID", "User Type"],
            "Employee Location": ["ID", "Location"],
            "Employee Status": ["ID", "Is Active"],
            "Add Employee": ["Employee Number", "Employee Name", "Employee Email", "User Type", "Location", "Manager Email"],
        },
        "site": {
            "Entity ID": ["ID", "Site Code"],
            "Site Number": ["ID", "Site"],
            "Site Name": ["ID", "Site Name"],
            "Sector": ["ID", "Sector"],
            "Segment": ["ID", "Segment"],
            "Division": ["ID", "Division"],
            "Region": ["ID", "Region"],
            "Zone": ["ID", "Zone"],
            "Country": ["ID", "Country"],
            "Controller": ["ID", "Controller ID", "Controller Name"],
            "New Site": ["Site Code", "Site Name", "Site", "Region", "Segment", "Sector", "Division", "Zone", "Country"],
        },
        "project": {
            "Project Name": ["ID", "Project Name"],
            "Project Location": ["ID", "Project Location"],
            "Assign TM": ["ID", "Transition Manager", "Transition Manager ID"],
            "Assign PM": ["ID", "Project Manager Email", "Project Manager ID"],
            "Add Project": ["Project Code", "Project Name", "Project Description", "Project Type", "Project Manager Email", "Transition Manager", "Project Location"],
        },
        "control": {
            "Name": ["ID", "Control Name"],
            "Process": ["ID", "Process"],
            "Description": ["ID", "Control Description"],
            "Frequency": ["ID", "Frequency"],
            "North Star": ["ID", "North Star Ownership"],
            "ARCs Related": ["ID", "ARCs Related"],
            "Add Control": ["Control Number", "Control Name", "Control Description", "Process", "Control Type", "Frequency"],
        },
    }
    
    entity_requests = request_columns.get(entity_type, {})
    return entity_requests.get(request_type, ["ID"])


def get_choice_field_values() -> dict:
    """
    Get the allowed values for choice/dropdown fields.
    These are the only valid values that can be used in CSV files.
    """
    return {
        # Central Repository choice fields
        "region": ["Asia Pac", "North America", "Europe", "South America", "APAC", "NA", "EU", "SA"],
        "frequency": ["Daily", "Weekly", "Bi-Weekly", "Monthly", "Quarterly", "Annually", "As Needed", "Ad-hoc"],
        "north_star": ["Yes", "No"],
        "sop_exist": ["Yes", "No", "Not Required", "N/A"],
        "is_month_end": ["Yes", "No", "true", "false", "1", "0"],
        "in_transition_scope": ["Yes", "No"],
        "in_optimization_scope": ["Yes", "No"],
        
        # Work Transition choice fields
        "cross_training_status": ["Not Started", "In Progress", "Completed", "Blocked", "N/A"],
        "guided_status": ["Not Started", "In Progress", "Completed", "Blocked", "N/A"],
        "unguided_status": ["Not Started", "In Progress", "Completed", "Blocked", "N/A"],
        "phase_status": ["Not Started", "In Progress", "Completed", "Blocked", "On Hold"],
        "sop_status": ["Approved", "Rejected", "Under Review", "Pending", "N/A", "Not Required"],
        
        # Employee choice fields
        "user_type": ["Admin", "User", "Manager", "Viewer", "Super Admin"],
        "is_active": ["Yes", "No", "true", "false", "1", "0", "Active", "Inactive"],
        
        # Control choice fields
        "arcs_related": ["Yes", "No"],
        "north_star_ownership": ["Yes", "No"],
    }


def validate_choice_field(field_name: str, value: str) -> tuple:
    """
    Validate that a value is valid for a choice field.
    
    Args:
        field_name: The database column name
        value: The value to validate
    
    Returns:
        Tuple of (is_valid, normalized_value_or_error_message)
    """
    choice_fields = get_choice_field_values()
    
    # Check if this field has choice constraints
    field_lower = field_name.lower()
    if field_lower not in choice_fields:
        return (True, value)  # Not a choice field, any value is OK
    
    allowed = choice_fields[field_lower]
    value_lower = value.strip().lower() if value else ""
    
    # Check against allowed values (case-insensitive)
    for av in allowed:
        if av.lower() == value_lower:
            # Return the properly-cased version
            return (True, av)
    
    return (False, f"'{value}' is not valid. Allowed values: {', '.join(allowed)}")
