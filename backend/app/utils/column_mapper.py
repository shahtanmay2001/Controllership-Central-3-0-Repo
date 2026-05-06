"""
Column Mapper Utility
Maps CSV header names (with various formats) to database field names.
Handles case-insensitivity, spaces, underscores, and common naming variations.
"""
from typing import Dict, List, Optional, Tuple

# =============================================================================
# CENTRAL REPOSITORY (Activities) COLUMN MAPPINGS
# Key: Database field name | Values: All accepted CSV header variations
# =============================================================================
ACTIVITY_COLUMN_ALIASES = {
    # Primary identifier
    "id": ["id", "ID", "Id", "activity_id", "ActivityID"],
    "line_number": ["line_number", "Line Number", "LineNumber", "Title", "TITLE", "Activity ID"],
    
    # Site/Location
    "site_code": ["site_code", "Site Code", "SiteCode", "EntityID", "Entity ID", "Site ID", "SiteID"],
    "site_name": ["site_name", "Site Name", "SiteName", "Site", "SITE"],
    "activity_location": ["activity_location", "Activity Location", "ActivityLocation", "Location"],
    "region": ["region", "Region", "REGION"],
    "segment": ["segment", "Segment", "SEGMENT"],
    
    # Activity classification
    "activity_type": ["activity_type", "Activity Type", "ActivityType", "Process", "Process (Level 2)", "Process Level 2"],
    "sub_activity": ["sub_activity", "Sub Activity", "SubActivity", "Sub Process", "Sub Process (Level 3)", "SubProcess", "Subprocess"],
    "activity_description": ["activity_description", "Activity Description", "ActivityDescription", "Description", "Activity Details", "Activity Details (Level 4)"],
    
    # Financial/Classification
    "fin_statement_category": ["fin_statement_category", "Fin Statement Category", "FinStatementCategory", "FSC", "Financial Category"],
    "normalized_activity_name": ["normalized_activity_name", "Normalized Activity Name", "NormalizedActivityName"],
    "purpose": ["purpose", "Purpose", "PURPOSE"],
    "system_application": ["system_application", "System Application", "SystemApplication", "System"],
    "north_star": ["north_star", "North Star", "NorthStar", "NS"],
    "gfa_fsc": ["gfa_fsc", "GFA FSC", "GFAFSC", "GFA"],
    
    # Time/Frequency
    "frequency": ["frequency", "Frequency", "FREQUENCY", "Freq"],
    "month": ["month", "Month", "MONTH"],
    "working_days_needed": ["working_days_needed", "Working Days Needed", "WorkingDaysNeeded", "Days"],
    "workday_kpi": ["workday_kpi", "Work Day KPI", "WorkDayKPI", "WD KPI", "WorkDay KPI", "Workday KPI"],
    "time_kpi": ["time_kpi", "Time KPI", "TimeKPI"],
    "week": ["week", "Week", "WEEK"],
    "total_estimated_time": ["total_estimated_time", "Total Estimated Time", "TotalEstimatedTime", "Total Estimated Time in Minutes"],
    "est_time": ["est_time", "Est Time", "EstTime", "Est Time in hr as per frequency", "Estimated Time"],
    "sequential_number": ["sequential_number", "Sequential Number", "SequentialNumber", "S.No.", "SNo", "S No", "Sequence"],
    
    # Personnel
    "first_owner": ["first_owner", "First Owner", "FirstOwner", "Activity Current Owner", "ActivityCurrentOwner", "Current Owner", "Owner"],
    "first_owner_email": ["first_owner_email", "First Owner Email", "FirstOwnerEmail", "Activity Owner Email", "Owner Email"],
    "employee_id": ["employee_id", "Employee ID", "EmployeeID", "Emp ID", "EmpID"],
    "second_owner": ["second_owner", "Second Owner", "SecondOwner", "Backup Owner"],
    "second_owner_email": ["second_owner_email", "Second Owner Email", "SecondOwnerEmail"],
    "crm_id": ["crm_id", "CRM ID", "CRMID", "CRM"],
    "crm_name": ["crm_name", "CRM Name", "CRMName"],
    "responsible_id": ["responsible_id", "Responsible ID", "ResponsibleID"],
    "responsible_name": ["responsible_name", "Responsible Name", "ResponsibleName", "Responsible"],
    "current_team_owner": ["current_team_owner", "Current Team Owner", "CurrentTeamOwner", "Activity Current Team Owner", "Team"],
    "controller_name": ["controller_name", "Controller Name", "ControllerName", "Controller"],
    "controller_email": ["controller_email", "Controller Email", "ControllerEmail"],
    
    # Control & SOP
    "control_id": ["control_id", "Control ID", "ControlID", "Control"],
    "sop_link": ["sop_link", "SOP Link", "SOPLink", "SOP URL"],
    "sop_exist": ["sop_exist", "SOP Exist", "SOPExist", "SOP", "Has SOP"],
    
    # Status
    "status": ["status", "Status", "STATUS"],
    "current_phase": ["current_phase", "Current Phase", "CurrentPhase", "Phase"],
    "phase_status": ["phase_status", "Phase Status", "PhaseStatus"],
    "in_transition_scope": ["in_transition_scope", "In Transition Scope", "InTransitionScope", "Transition Scope"],
    "in_optimization_scope": ["in_optimization_scope", "In Optimization Scope", "InOptimizationScope", "Optimization Scope"],
    
    # Flags
    "is_month_end": ["is_month_end", "Is Month End", "IsMonthEnd", "In Month End Check List Scope", "MEC", "Month End", "In MEC Scope"],
    "is_critical": ["is_critical", "Is Critical", "IsCritical", "Critical"],
    "requires_sox": ["requires_sox", "Requires SOX", "RequiresSOX", "SOX"],
    "is_deleted": ["is_deleted", "Is Deleted", "IsDeleted", "Deleted"],
}

# =============================================================================
# WORK TRANSITION COLUMN MAPPINGS
# =============================================================================
WORK_TRANSITION_COLUMN_ALIASES = {
    "id": ["id", "ID", "Id", "WT_ID", "WTID"],
    "line_number": ["line_number", "Line Number", "LineNumber", "Title", "WT Title"],
    
    # Site/Location
    "site_code": ["site_code", "Site Code", "SiteCode", "EntityID", "Entity ID"],
    "site_name": ["site_name", "Site Name", "SiteName", "Site"],
    "activity_location": ["activity_location", "Activity Location", "ActivityLocation", "Location"],
    "region": ["region", "Region", "REGION"],
    "segment": ["segment", "Segment", "SEGMENT"],
    
    # Activity
    "activity_type": ["activity_type", "Activity Type", "ActivityType", "Process", "Process (Level 2)"],
    "sub_activity": ["sub_activity", "Sub Activity", "SubActivity", "Sub Process", "Sub Process (Level 3)"],
    "activity_description": ["activity_description", "Activity Description", "ActivityDescription", "Description"],
    
    # Ownership
    "from_owner": ["from_owner", "From Owner", "FromOwner", "Current Owner", "CurrentOwner"],
    "from_owner_email": ["from_owner_email", "From Owner Email", "FromOwnerEmail", "Current Owner Email"],
    "to_owner": ["to_owner", "To Owner", "ToOwner", "Future Owner", "FutureOwner"],
    "to_owner_email": ["to_owner_email", "To Owner Email", "ToOwnerEmail", "Future Owner Email"],
    "from_team": ["from_team", "From Team", "FromTeam", "Current Team", "CurrentTeam"],
    "to_team": ["to_team", "To Team", "ToTeam", "Future Team", "FutureTeam", "Activity Future Team"],
    
    # Project
    "project_id": ["project_id", "Project ID", "ProjectID"],
    "project_name": ["project_name", "Project Name", "ProjectName", "Project"],
    "sprint": ["sprint", "Sprint", "SPRINT"],
    
    # Phases
    "phase_status": ["phase_status", "Phase Status", "PhaseStatus", "Phase"],
    "cross_training_status": ["cross_training_status", "Cross Training Status", "CrossTrainingStatus", "Cross Training"],
    "guided_status": ["guided_status", "Guided Status", "GuidedStatus", "Guided"],
    "unguided_status": ["unguided_status", "Unguided Status", "UnguidedStatus", "Unguided"],
    
    # SOP
    "sop_status": ["sop_status", "SOP Status", "SOPStatus"],
    "sop_link": ["sop_link", "SOP Link", "SOPLink"],
    "sop_approver": ["sop_approver", "SOP Approver", "SOPApprover"],
    "sop_approver_email": ["sop_approver_email", "SOP Approver Email", "SOPApproverEmail"],
    
    # Flags
    "is_active": ["is_active", "Is Active", "IsActive", "Active"],
}

# =============================================================================
# EMPLOYEE COLUMN MAPPINGS
# =============================================================================
EMPLOYEE_COLUMN_ALIASES = {
    "id": ["id", "ID", "Id"],
    "employee_number": ["employee_number", "Employee Number", "EmployeeNumber", "Emp No", "EmpNo", "Employee No"],
    "employee_name": ["employee_name", "Employee Name", "EmployeeName", "Name", "Full Name"],
    "employee_email": ["employee_email", "Employee Email", "EmployeeEmail", "Email", "E-mail"],
    "user_type": ["user_type", "User Type", "UserType", "Type", "Type of User"],
    "location": ["location", "Location", "LOCATION", "Employee Location"],
    "manager_email": ["manager_email", "Manager Email", "ManagerEmail", "Manager"],
    "is_active": ["is_active", "Is Active", "IsActive", "Active", "Employee Status"],
}

# =============================================================================
# SITE COLUMN MAPPINGS
# =============================================================================
SITE_COLUMN_ALIASES = {
    "id": ["id", "ID", "Id"],
    "site_code": ["site_code", "Site Code", "SiteCode", "Entity ID", "EntityID"],
    "site": ["site", "Site", "SITE", "Site Number"],
    "site_name": ["site_name", "Site Name", "SiteName"],
    "sector": ["sector", "Sector", "SECTOR"],
    "segment": ["segment", "Segment", "SEGMENT"],
    "division": ["division", "Division", "DIVISION"],
    "region": ["region", "Region", "REGION"],
    "zone": ["zone", "Zone", "ZONE"],
    "country": ["country", "Country", "COUNTRY"],
    "controller_id": ["controller_id", "Controller ID", "ControllerID"],
    "controller_name": ["controller_name", "Controller Name", "ControllerName", "Controller"],
}

# =============================================================================
# PROJECT COLUMN MAPPINGS
# =============================================================================
PROJECT_COLUMN_ALIASES = {
    "id": ["id", "ID", "Id"],
    "project_code": ["project_code", "Project Code", "ProjectCode"],
    "project_name": ["project_name", "Project Name", "ProjectName", "Name"],
    "project_description": ["project_description", "Project Description", "ProjectDescription", "Description"],
    "project_type": ["project_type", "Project Type", "ProjectType", "Type"],
    "project_location": ["project_location", "Project Location", "ProjectLocation", "Location"],
    "project_manager_email": ["project_manager_email", "Project Manager Email", "ProjectManagerEmail", "PM Email"],
    "project_manager_id": ["project_manager_id", "Project Manager ID", "ProjectManagerID", "PM ID"],
    "transition_manager": ["transition_manager", "Transition Manager", "TransitionManager", "TM"],
    "transition_manager_id": ["transition_manager_id", "Transition Manager ID", "TransitionManagerID", "TM ID"],
}

# =============================================================================
# CONTROL COLUMN MAPPINGS
# =============================================================================
CONTROL_COLUMN_ALIASES = {
    "id": ["id", "ID", "Id"],
    "control_number": ["control_number", "Control Number", "ControlNumber", "Control No"],
    "control_name": ["control_name", "Control Name", "ControlName", "Name"],
    "control_description": ["control_description", "Control Description", "ControlDescription", "Description"],
    "process": ["process", "Process", "PROCESS"],
    "control_type": ["control_type", "Control Type", "ControlType", "Type"],
    "frequency": ["frequency", "Frequency", "FREQUENCY"],
    "north_star_ownership": ["north_star_ownership", "North Star Ownership", "NorthStarOwnership", "North Star"],
    "arcs_related": ["arcs_related", "ARCs Related", "ARCsRelated", "ARCs"],
}

# =============================================================================
# ENTITY TO ALIAS MAP
# =============================================================================
ENTITY_ALIAS_MAPS = {
    "central-repository": ACTIVITY_COLUMN_ALIASES,
    "work-transition": WORK_TRANSITION_COLUMN_ALIASES,
    "employee": EMPLOYEE_COLUMN_ALIASES,
    "site": SITE_COLUMN_ALIASES,
    "project": PROJECT_COLUMN_ALIASES,
    "control": CONTROL_COLUMN_ALIASES,
}


def normalize_column_name(col_name: str) -> str:
    """Normalize a column name for comparison (lowercase, no spaces, no underscores)"""
    return col_name.lower().replace(" ", "").replace("_", "").replace("-", "").replace(".", "")


def build_lookup_table(alias_map: Dict[str, List[str]]) -> Dict[str, str]:
    """
    Build a reverse lookup table: normalized_alias -> db_field_name
    """
    lookup = {}
    for db_field, aliases in alias_map.items():
        for alias in aliases:
            normalized = normalize_column_name(alias)
            lookup[normalized] = db_field
    return lookup


# Pre-built lookup tables for performance
ACTIVITY_LOOKUP = build_lookup_table(ACTIVITY_COLUMN_ALIASES)
WORK_TRANSITION_LOOKUP = build_lookup_table(WORK_TRANSITION_COLUMN_ALIASES)
EMPLOYEE_LOOKUP = build_lookup_table(EMPLOYEE_COLUMN_ALIASES)
SITE_LOOKUP = build_lookup_table(SITE_COLUMN_ALIASES)
PROJECT_LOOKUP = build_lookup_table(PROJECT_COLUMN_ALIASES)
CONTROL_LOOKUP = build_lookup_table(CONTROL_COLUMN_ALIASES)

ENTITY_LOOKUPS = {
    "central-repository": ACTIVITY_LOOKUP,
    "work-transition": WORK_TRANSITION_LOOKUP,
    "employee": EMPLOYEE_LOOKUP,
    "site": SITE_LOOKUP,
    "project": PROJECT_LOOKUP,
    "control": CONTROL_LOOKUP,
}


def map_csv_row_to_db_fields(entity: str, csv_row: Dict[str, any]) -> Dict[str, any]:
    """
    Map a CSV row (with any column naming format) to database field names.
    
    Args:
        entity: The target entity (e.g., 'central-repository', 'employee')
        csv_row: Dictionary with CSV column names as keys
        
    Returns:
        Dictionary with database field names as keys
    """
    lookup = ENTITY_LOOKUPS.get(entity, {})
    mapped_row = {}
    
    for csv_col, value in csv_row.items():
        if csv_col is None or value is None:
            continue
            
        normalized = normalize_column_name(csv_col)
        db_field = lookup.get(normalized)
        
        if db_field:
            mapped_row[db_field] = value
        else:
            # If no mapping found, try the column name as-is (lowercase)
            mapped_row[csv_col.lower().replace(" ", "_")] = value
    
    return mapped_row


def get_display_name_for_field(entity: str, db_field: str) -> str:
    """
    Get the user-friendly display name for a database field.
    Returns the first alias (which should be the canonical display name).
    """
    alias_map = ENTITY_ALIAS_MAPS.get(entity, {})
    aliases = alias_map.get(db_field, [])
    if aliases and len(aliases) > 1:
        # Return the second alias (first after the db_field name itself), which is usually the display name
        return aliases[1]
    return db_field


def validate_csv_headers(entity: str, csv_headers: List[str]) -> Tuple[bool, List[str], List[str]]:
    """
    Validate CSV headers against expected fields for an entity.
    
    Returns:
        Tuple of (is_valid, matched_fields, unmatched_headers)
    """
    lookup = ENTITY_LOOKUPS.get(entity, {})
    matched = []
    unmatched = []
    
    for header in csv_headers:
        if header is None:
            continue
        normalized = normalize_column_name(header)
        db_field = lookup.get(normalized)
        if db_field:
            matched.append(db_field)
        else:
            unmatched.append(header)
    
    # Check if we have at least an ID field
    has_id = "id" in matched or "line_number" in matched or any(
        f.endswith("_number") or f.endswith("_code") for f in matched
    )
    
    return has_id, matched, unmatched


# =============================================================================
# CHOICE FIELD VALIDATIONS
# =============================================================================
CHOICE_FIELDS = {
    "central-repository": {
        "region": ["Asia Pac", "North America", "Europe", "South America", "LATAM", "EMEA", "APAC", "NA"],
        "frequency": ["Daily", "Weekly", "Monthly", "Quarterly", "Annually", "Ad-hoc", "As needed"],
        "sop_exist": ["Yes", "No", "Not Required", "N/A"],
        "north_star": ["Yes", "No"],
        "is_month_end": ["Yes", "No", "true", "false", "1", "0"],
        "in_transition_scope": ["Yes", "No"],
        "status": ["Active", "Inactive", "Pending", "Completed"],
    },
    "work-transition": {
        "region": ["Asia Pac", "North America", "Europe", "South America", "LATAM", "EMEA", "APAC", "NA"],
        "phase_status": ["Not Started", "In Progress", "Completed", "Blocked", "On Hold"],
        "cross_training_status": ["Not Started", "In Progress", "Completed", "Blocked", "N/A"],
        "guided_status": ["Not Started", "In Progress", "Completed", "Blocked", "N/A"],
        "unguided_status": ["Not Started", "In Progress", "Completed", "Blocked", "N/A"],
        "sop_status": ["Approved", "Rejected", "Under Review", "Pending", "N/A", "Not Required"],
    },
    "employee": {
        "user_type": ["Admin", "User", "Manager", "Viewer", "Power User"],
        "is_active": ["Yes", "No", "true", "false", "1", "0", "Active", "Inactive"],
    },
    "site": {
        "region": ["Asia Pac", "North America", "Europe", "South America", "LATAM", "EMEA", "APAC", "NA"],
    },
    "project": {},
    "control": {
        "frequency": ["Daily", "Weekly", "Monthly", "Quarterly", "Annually"],
        "north_star_ownership": ["Yes", "No"],
        "arcs_related": ["Yes", "No"],
    },
}


def validate_choice_value(entity: str, field: str, value: str) -> Tuple[bool, Optional[str]]:
    """
    Validate that a value is a valid choice for a choice field.
    Case-insensitive comparison.
    
    Returns:
        Tuple of (is_valid, corrected_value or None)
    """
    entity_choices = CHOICE_FIELDS.get(entity, {})
    field_choices = entity_choices.get(field, [])
    
    if not field_choices:
        # No restrictions for this field
        return True, value
    
    # Case-insensitive match
    value_lower = value.lower().strip()
    for choice in field_choices:
        if choice.lower() == value_lower:
            return True, choice  # Return the canonical casing
    
    return False, None


def get_choice_values(entity: str, field: str) -> List[str]:
    """Get the valid choice values for a field."""
    entity_choices = CHOICE_FIELDS.get(entity, {})
    return entity_choices.get(field, [])
