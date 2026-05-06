-- =====================================================
-- Controllership Central - Database Schema
-- Replaces 24 SharePoint Lists
-- Optimized for 200,000+ activities, 2,000+ users
-- =====================================================

-- =====================================================
-- 1. MASTER DATA TABLES
-- =====================================================

-- Employees (replaces Employee.csv)
CREATE TABLE employees (
    id INT PRIMARY KEY IDENTITY(1,1),
    employee_number NVARCHAR(50) UNIQUE NOT NULL,
    employee_name NVARCHAR(200) NOT NULL,
    employee_email NVARCHAR(200) UNIQUE NOT NULL,
    user_type NVARCHAR(50), -- Admin, User, Manager
    role_id INT,
    team_id INT,
    location NVARCHAR(100),
    manager_email NVARCHAR(200),
    is_active BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    INDEX idx_employee_email (employee_email),
    INDEX idx_employee_number (employee_number),
    INDEX idx_is_active (is_active)
);

-- Sites (replaces Sites.csv)
CREATE TABLE sites (
    id INT PRIMARY KEY IDENTITY(1,1),
    site_code NVARCHAR(50) UNIQUE NOT NULL,
    site_name NVARCHAR(200) NOT NULL,
    region NVARCHAR(50), -- North America, South America, Europe, etc.
    location NVARCHAR(100), -- NAC, PLANT, TAX, GFA, etc.
    segment NVARCHAR(50),
    site_controller_email NVARCHAR(200),
    tm_email NVARCHAR(200), -- Team Manager
    pm_email NVARCHAR(200), -- Project Manager
    is_active BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    INDEX idx_site_code (site_code),
    INDEX idx_region (region),
    INDEX idx_segment (segment)
);

-- Projects (replaces Projects.csv)
CREATE TABLE projects (
    id INT PRIMARY KEY IDENTITY(1,1),
    project_code NVARCHAR(50) UNIQUE NOT NULL,
    project_name NVARCHAR(200) NOT NULL,
    project_owner_email NVARCHAR(200),
    status NVARCHAR(50), -- Active, Completed, On Hold
    start_date DATE,
    end_date DATE,
    description NVARCHAR(MAX),
    is_active BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    INDEX idx_project_code (project_code),
    INDEX idx_status (status)
);

-- Controls (replaces Controls.csv - SOX controls)
CREATE TABLE controls (
    id INT PRIMARY KEY IDENTITY(1,1),
    control_code NVARCHAR(50) UNIQUE NOT NULL,
    control_name NVARCHAR(500) NOT NULL,
    control_profile NVARCHAR(100),
    control_category NVARCHAR(100), -- IN (Inventory), OC (Order to Cash), PP (Purchase to Pay), etc.
    description NVARCHAR(MAX),
    is_active BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    INDEX idx_control_code (control_code),
    INDEX idx_control_category (control_category)
);

-- Teams (replaces Teams.csv)
CREATE TABLE teams (
    id INT PRIMARY KEY IDENTITY(1,1),
    team_code NVARCHAR(50) UNIQUE NOT NULL,
    team_name NVARCHAR(200) NOT NULL,
    description NVARCHAR(MAX),
    is_active BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE()
);

-- Roles (replaces Role.csv)
CREATE TABLE roles (
    id INT PRIMARY KEY IDENTITY(1,1),
    role_code NVARCHAR(50) UNIQUE NOT NULL,
    role_name NVARCHAR(100) NOT NULL,
    permissions NVARCHAR(MAX), -- JSON array of permissions
    is_active BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE()
);

-- =====================================================
-- 2. ACTIVITIES & TRANSITIONS
-- =====================================================

-- Activities Central Repository (replaces Activities Central Repository.csv)
-- This is the MAIN table - optimized for 200,000+ rows
CREATE TABLE activities_central_repository (
    id INT PRIMARY KEY IDENTITY(1,1),
    data_gathering_id NVARCHAR(100) UNIQUE NOT NULL, -- Activity unique identifier
    
    -- Activity Details
    activity_level_1 NVARCHAR(200), -- Process (Level 1)
    activity_level_2 NVARCHAR(200), -- Process (Level 2)
    activity_level_3 NVARCHAR(500), -- SubProcess (Level 3)
    activity_level_4 NVARCHAR(500) NOT NULL, -- Activity Details (Level 4)
    
    -- Location & Organization
    site_id INT,
    segment NVARCHAR(50),
    region NVARCHAR(50),
    location NVARCHAR(100),
    
    -- Ownership
    current_team_owner NVARCHAR(100),
    current_owner_email NVARCHAR(200),
    current_owner_id INT,
    
    -- Classification
    north_star NVARCHAR(50), -- Classification type
    financial_statement_category NVARCHAR(100),
    controls NVARCHAR(500), -- Control codes (comma-separated or JSON)
    
    -- Timing & Frequency
    frequency NVARCHAR(50), -- Monthly, Weekly, Daily, etc.
    workday_kpi NVARCHAR(50), -- WD0, WD1, WD-1, etc.
    time_kpi NVARCHAR(50),
    week NVARCHAR(50), -- Week 1, Week 2, etc.
    total_estimated_time_minutes INT,
    estimated_time_hours_per_frequency DECIMAL(10,2),
    
    -- SOP & Documentation
    sop_link NVARCHAR(500),
    
    -- Status Flags
    in_transition_scope BIT DEFAULT 0,
    in_mec BIT DEFAULT 0, -- Month End Checklist flag
    
    -- Metadata
    created_by NVARCHAR(200),
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_by NVARCHAR(200),
    updated_at DATETIME2 DEFAULT GETDATE(),
    
    -- Foreign Keys
    FOREIGN KEY (site_id) REFERENCES sites(id),
    FOREIGN KEY (current_owner_id) REFERENCES employees(id),
    
    -- Performance Indexes (CRITICAL for 200K+ rows)
    INDEX idx_data_gathering_id (data_gathering_id),
    INDEX idx_site_id (site_id),
    INDEX idx_segment (segment),
    INDEX idx_current_owner_id (current_owner_id),
    INDEX idx_activity_level_2 (activity_level_2),
    INDEX idx_activity_level_3 (activity_level_3),
    INDEX idx_in_transition_scope (in_transition_scope),
    INDEX idx_in_mec (in_mec),
    INDEX idx_created_at (created_at),
    -- Composite indexes for common queries
    INDEX idx_site_segment (site_id, segment),
    INDEX idx_owner_transition (current_owner_id, in_transition_scope),
    INDEX idx_search_activity (activity_level_4, site_id, segment)
);

-- Work Transitions (replaces Work Transitions - activities being transitioned)
CREATE TABLE work_transitions (
    id INT PRIMARY KEY IDENTITY(1,1),
    activity_id INT NOT NULL, -- Links to activities_central_repository
    
    -- Activity Snapshot (denormalized for performance)
    data_gathering_id NVARCHAR(100) NOT NULL,
    activity_details_level_4 NVARCHAR(500) NOT NULL,
    site_id INT,
    segment NVARCHAR(50),
    region NVARCHAR(50),
    
    -- Current & Future Ownership
    current_owner_id INT,
    current_owner_email NVARCHAR(200),
    current_owner_name NVARCHAR(200),
    future_owner_id INT,
    future_owner_email NVARCHAR(200),
    future_owner_name NVARCHAR(200),
    
    -- Team Ownership
    current_team_owner NVARCHAR(100),
    future_team_owner NVARCHAR(100),
    future_team_process NVARCHAR(200),
    future_team_subprocess NVARCHAR(500),
    
    -- Phase Tracking
    sop_hand_off_status NVARCHAR(50) DEFAULT 'Not Started', 
    -- Not Started, Scheduled, Re Scheduled, In Progress, Completed, Issue Logged, Training Not Required
    
    guided_phase_status NVARCHAR(50) DEFAULT 'Not Started',
    -- Not Started, Issue Logged, In Progress, Trainee - Completed, Trainer – Approved, Training Not Required
    
    unguided_phase_status NVARCHAR(50) DEFAULT 'Not Started',
    -- Not Started, Issue Logged, In Progress, Trainee - Completed, Trainer - Go-Live, Training Not Required
    
    cross_training_status NVARCHAR(50) DEFAULT 'Not Started',
    -- Not Started, Issue Logged, In Progress, Completed, Training Not Required
    
    sop_approval_status NVARCHAR(50) DEFAULT 'Not Started',
    -- Not Started, Approved, Under Review, Rejected, Approval Not Required
    
    -- Activity Properties
    sop_link NVARCHAR(500),
    frequency NVARCHAR(50),
    workday_kpi NVARCHAR(50),
    time_kpi NVARCHAR(50),
    week NVARCHAR(50),
    total_estimated_time_minutes INT,
    estimated_time_hours_per_frequency DECIMAL(10,2),
    
    -- Dates
    transition_start_date DATE,
    transition_end_date DATE,
    
    -- Metadata
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    
    -- Foreign Keys
    FOREIGN KEY (activity_id) REFERENCES activities_central_repository(id),
    FOREIGN KEY (site_id) REFERENCES sites(id),
    FOREIGN KEY (current_owner_id) REFERENCES employees(id),
    FOREIGN KEY (future_owner_id) REFERENCES employees(id),
    
    -- Indexes
    INDEX idx_activity_id (activity_id),
    INDEX idx_current_owner_id (current_owner_id),
    INDEX idx_future_owner_id (future_owner_id),
    INDEX idx_guided_phase_status (guided_phase_status),
    INDEX idx_unguided_phase_status (unguided_phase_status),
    INDEX idx_data_gathering_id (data_gathering_id),
    INDEX idx_site_segment (site_id, segment)
);

-- =====================================================
-- 3. ISSUE TRACKING
-- =====================================================

-- Issue Log (replaces Issue Log.csv)
CREATE TABLE issue_log (
    id INT PRIMARY KEY IDENTITY(1,1),
    
    -- Activity Reference
    activity_id INT,
    data_gathering_id NVARCHAR(100),
    activity_details_level_4 NVARCHAR(500),
    work_transition_id INT, -- If logged during transition
    
    -- Issue Details
    issue_type NVARCHAR(100), -- System, Process, Training, Documentation, etc.
    issue_description NVARCHAR(MAX) NOT NULL,
    severity NVARCHAR(50) NOT NULL, -- Low, Medium, High
    issue_status NVARCHAR(50) DEFAULT 'Submitted', -- Submitted, In Progress, Completed
    
    -- People
    requestor_email NVARCHAR(200) NOT NULL,
    requestor_name NVARCHAR(200),
    resolution_owner_id INT NOT NULL,
    resolution_owner_email NVARCHAR(200) NOT NULL,
    
    -- Resolution
    resolution_notes NVARCHAR(MAX),
    resolution_date DATETIME2,
    
    -- Metadata
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    
    -- Foreign Keys
    FOREIGN KEY (activity_id) REFERENCES activities_central_repository(id),
    FOREIGN KEY (work_transition_id) REFERENCES work_transitions(id),
    FOREIGN KEY (resolution_owner_id) REFERENCES employees(id),
    
    -- Indexes
    INDEX idx_resolution_owner_id (resolution_owner_id),
    INDEX idx_issue_status (issue_status),
    INDEX idx_severity (severity),
    INDEX idx_activity_id (activity_id),
    INDEX idx_created_at (created_at)
);

-- Activity Notes (replaces Activity Notes.csv)
CREATE TABLE activity_notes (
    id INT PRIMARY KEY IDENTITY(1,1),
    activity_id INT NOT NULL,
    work_transition_id INT, -- If note is for transition
    
    note_type NVARCHAR(50), -- General Comment, Follow Up, Status Update, Meeting Summary
    note_phase NVARCHAR(50), -- Guided, Unguided, SOP Hand Off/Cross Training
    note_text NVARCHAR(MAX) NOT NULL,
    
    author_email NVARCHAR(200) NOT NULL,
    author_name NVARCHAR(200),
    
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    
    FOREIGN KEY (activity_id) REFERENCES activities_central_repository(id),
    FOREIGN KEY (work_transition_id) REFERENCES work_transitions(id),
    
    INDEX idx_activity_id (activity_id),
    INDEX idx_work_transition_id (work_transition_id),
    INDEX idx_created_at (created_at)
);

-- =====================================================
-- 4. MONTH END CHECKLIST (MEC)
-- =====================================================

-- Month End Checklist Status (global MEC on/off toggle)
CREATE TABLE mec_status (
    id INT PRIMARY KEY DEFAULT 1, -- Only 1 row
    mec_enabled BIT DEFAULT 0,
    current_period NVARCHAR(50), -- e.g., "Jan 2026"
    updated_by NVARCHAR(200),
    updated_at DATETIME2 DEFAULT GETDATE(),
    CONSTRAINT chk_single_row CHECK (id = 1)
);

-- Month End Checklist (replaces Month End Checklist.csv)
CREATE TABLE month_end_checklist (
    id INT PRIMARY KEY IDENTITY(1,1),
    activity_id INT NOT NULL,
    
    -- Activity Snapshot
    data_gathering_id NVARCHAR(100),
    activity_details_level_4 NVARCHAR(500),
    site_id INT,
    
    -- MEC Specific
    checklist_item_name NVARCHAR(500),
    checklist_status NVARCHAR(50) DEFAULT 'Pending', -- Pending, In Progress, Completed
    assigned_to_id INT,
    due_date DATE,
    completed_date DATE,
    
    -- Period
    period NVARCHAR(50), -- Jan 2026
    
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    
    FOREIGN KEY (activity_id) REFERENCES activities_central_repository(id),
    FOREIGN KEY (site_id) REFERENCES sites(id),
    FOREIGN KEY (assigned_to_id) REFERENCES employees(id),
    
    INDEX idx_activity_id (activity_id),
    INDEX idx_assigned_to_id (assigned_to_id),
    INDEX idx_period (period),
    INDEX idx_checklist_status (checklist_status)
);

-- =====================================================
-- 5. UPDATE REQUEST SYSTEM (RUR)
-- =====================================================

-- Central Repository Update Requests
CREATE TABLE central_repository_update_requests (
    id INT PRIMARY KEY IDENTITY(1,1),
    
    -- Requestor
    requestor_name NVARCHAR(200) NOT NULL,
    requestor_email NVARCHAR(200) NOT NULL,
    
    -- Request Type
    request_type NVARCHAR(100) NOT NULL, 
    -- Location, Time, Process/Subprocess, Controls, Ownership, SOP, North Star, 
    -- Financial Statement Category, Month End, New Activities Upload
    
    -- Activity Reference
    activity_id INT, -- NULL for new activities
    data_gathering_id NVARCHAR(100),
    
    -- Request Details (JSON format for flexibility)
    request_data NVARCHAR(MAX) NOT NULL, -- JSON with specific fields per request type
    justification NVARCHAR(MAX),
    
    -- Status
    request_status NVARCHAR(50) DEFAULT 'Pending', -- Pending, Approved, Rejected, In Progress, Completed
    reviewed_by NVARCHAR(200),
    review_notes NVARCHAR(MAX),
    reviewed_at DATETIME2,
    
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    
    FOREIGN KEY (activity_id) REFERENCES activities_central_repository(id),
    
    INDEX idx_requestor_email (requestor_email),
    INDEX idx_request_status (request_status),
    INDEX idx_request_type (request_type),
    INDEX idx_created_at (created_at)
);

-- Work Transition Update Requests
CREATE TABLE work_transition_update_requests (
    id INT PRIMARY KEY IDENTITY(1,1),
    
    requestor_name NVARCHAR(200) NOT NULL,
    requestor_email NVARCHAR(200) NOT NULL,
    
    request_type NVARCHAR(100) NOT NULL,
    -- Process/SubProcess, Time, Ownership, SOP, Projects, Transition Phases
    
    work_transition_id INT NOT NULL,
    request_data NVARCHAR(MAX) NOT NULL, -- JSON
    justification NVARCHAR(MAX),
    
    request_status NVARCHAR(50) DEFAULT 'Pending',
    reviewed_by NVARCHAR(200),
    review_notes NVARCHAR(MAX),
    reviewed_at DATETIME2,
    
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    
    FOREIGN KEY (work_transition_id) REFERENCES work_transitions(id),
    
    INDEX idx_work_transition_id (work_transition_id),
    INDEX idx_request_status (request_status),
    INDEX idx_created_at (created_at)
);

-- Employee Update Requests
CREATE TABLE employee_update_requests (
    id INT PRIMARY KEY IDENTITY(1,1),
    
    requestor_name NVARCHAR(200) NOT NULL,
    requestor_email NVARCHAR(200) NOT NULL,
    
    request_type NVARCHAR(100) NOT NULL, -- User Information, User Profile, New User
    
    employee_id INT, -- NULL for new employee
    request_data NVARCHAR(MAX) NOT NULL, -- JSON
    justification NVARCHAR(MAX),
    
    request_status NVARCHAR(50) DEFAULT 'Pending',
    reviewed_by NVARCHAR(200),
    review_notes NVARCHAR(MAX),
    reviewed_at DATETIME2,
    
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    
    INDEX idx_request_status (request_status),
    INDEX idx_created_at (created_at)
);

-- Sites, Projects, Controls Update Requests (similar structure)
CREATE TABLE sites_update_requests (
    id INT PRIMARY KEY IDENTITY(1,1),
    requestor_name NVARCHAR(200) NOT NULL,
    requestor_email NVARCHAR(200) NOT NULL,
    request_type NVARCHAR(100) NOT NULL,
    site_id INT,
    request_data NVARCHAR(MAX) NOT NULL,
    justification NVARCHAR(MAX),
    request_status NVARCHAR(50) DEFAULT 'Pending',
    reviewed_by NVARCHAR(200),
    review_notes NVARCHAR(MAX),
    reviewed_at DATETIME2,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    FOREIGN KEY (site_id) REFERENCES sites(id),
    INDEX idx_request_status (request_status)
);

CREATE TABLE projects_update_requests (
    id INT PRIMARY KEY IDENTITY(1,1),
    requestor_name NVARCHAR(200) NOT NULL,
    requestor_email NVARCHAR(200) NOT NULL,
    request_type NVARCHAR(100) NOT NULL,
    project_id INT,
    request_data NVARCHAR(MAX) NOT NULL,
    justification NVARCHAR(MAX),
    request_status NVARCHAR(50) DEFAULT 'Pending',
    reviewed_by NVARCHAR(200),
    review_notes NVARCHAR(MAX),
    reviewed_at DATETIME2,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    FOREIGN KEY (project_id) REFERENCES projects(id),
    INDEX idx_request_status (request_status)
);

CREATE TABLE controls_update_requests (
    id INT PRIMARY KEY IDENTITY(1,1),
    requestor_name NVARCHAR(200) NOT NULL,
    requestor_email NVARCHAR(200) NOT NULL,
    request_type NVARCHAR(100) NOT NULL,
    control_id INT,
    request_data NVARCHAR(MAX) NOT NULL,
    justification NVARCHAR(MAX),
    request_status NVARCHAR(50) DEFAULT 'Pending',
    reviewed_by NVARCHAR(200),
    review_notes NVARCHAR(MAX),
    reviewed_at DATETIME2,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    FOREIGN KEY (control_id) REFERENCES controls(id),
    INDEX idx_request_status (request_status)
);

-- =====================================================
-- 6. SUPPORTING TABLES
-- =====================================================

-- SOP Approvers (replaces SOP Approvers.csv)
CREATE TABLE sop_approvers (
    id INT PRIMARY KEY IDENTITY(1,1),
    approver_email NVARCHAR(200) NOT NULL,
    approver_name NVARCHAR(200),
    team NVARCHAR(100),
    approval_level INT, -- 1 = First Level, 2 = Second Level, etc.
    is_active BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE(),
    INDEX idx_approver_email (approver_email),
    INDEX idx_team (team)
);

-- Sprint (replaces Sprint.csv - for sprint planning)
CREATE TABLE sprints (
    id INT PRIMARY KEY IDENTITY(1,1),
    sprint_name NVARCHAR(100) NOT NULL,
    start_date DATE,
    end_date DATE,
    status NVARCHAR(50), -- Planning, Active, Completed
    description NVARCHAR(MAX),
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE()
);

-- Templates Repository (replaces Templates Repository.csv)
CREATE TABLE templates (
    id INT PRIMARY KEY IDENTITY(1,1),
    template_name NVARCHAR(200) NOT NULL,
    template_category NVARCHAR(100), -- SOP, Training, Report, etc.
    file_url NVARCHAR(500),
    description NVARCHAR(MAX),
    is_active BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    INDEX idx_template_category (template_category)
);

-- Solutions Useful Links (replaces Solutions Useful Links.csv)
CREATE TABLE useful_links (
    id INT PRIMARY KEY IDENTITY(1,1),
    link_title NVARCHAR(200) NOT NULL,
    link_url NVARCHAR(500) NOT NULL,
    link_category NVARCHAR(100),
    description NVARCHAR(MAX),
    is_active BIT DEFAULT 1,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE()
);

-- Change Hub (replaces Change Hub.csv - for change tracking)
CREATE TABLE change_hub (
    id INT PRIMARY KEY IDENTITY(1,1),
    change_type NVARCHAR(100), -- Feature, Bug Fix, Enhancement, etc.
    change_title NVARCHAR(200) NOT NULL,
    change_description NVARCHAR(MAX),
    affected_module NVARCHAR(100),
    implemented_by NVARCHAR(200),
    implementation_date DATE,
    status NVARCHAR(50), -- Planned, In Progress, Deployed, Rolled Back
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    INDEX idx_status (status),
    INDEX idx_implementation_date (implementation_date)
);

-- General Request Tracker (replaces General Request Tracker.csv)
CREATE TABLE general_requests (
    id INT PRIMARY KEY IDENTITY(1,1),
    requestor_name NVARCHAR(200) NOT NULL,
    requestor_email NVARCHAR(200) NOT NULL,
    request_category NVARCHAR(100), -- Support, Feature Request, Bug Report, etc.
    request_title NVARCHAR(200) NOT NULL,
    request_description NVARCHAR(MAX) NOT NULL,
    priority NVARCHAR(50), -- Low, Medium, High, Critical
    status NVARCHAR(50) DEFAULT 'New', -- New, In Progress, Resolved, Closed
    assigned_to NVARCHAR(200),
    resolution_notes NVARCHAR(MAX),
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    resolved_at DATETIME2,
    INDEX idx_status (status),
    INDEX idx_requestor_email (requestor_email),
    INDEX idx_assigned_to (assigned_to),
    INDEX idx_created_at (created_at)
);

-- =====================================================
-- 7. AUDIT & LOGGING
-- =====================================================

-- Audit Log (for compliance and debugging)
CREATE TABLE audit_log (
    id BIGINT PRIMARY KEY IDENTITY(1,1),
    user_email NVARCHAR(200) NOT NULL,
    action NVARCHAR(100) NOT NULL, -- CREATE, UPDATE, DELETE, LOGIN, EXPORT, etc.
    entity_type NVARCHAR(100), -- activities, employees, sites, etc.
    entity_id INT,
    old_values NVARCHAR(MAX), -- JSON
    new_values NVARCHAR(MAX), -- JSON
    ip_address NVARCHAR(50),
    user_agent NVARCHAR(500),
    created_at DATETIME2 DEFAULT GETDATE(),
    INDEX idx_user_email (user_email),
    INDEX idx_action (action),
    INDEX idx_entity_type (entity_type),
    INDEX idx_created_at (created_at)
);

-- =====================================================
-- 8. INITIAL DATA INSERTS
-- =====================================================

-- Insert default MEC status record
INSERT INTO mec_status (id, mec_enabled, current_period, updated_at)
VALUES (1, 0, NULL, GETDATE());

-- Insert default admin users (update with actual emails)
INSERT INTO employees (employee_number, employee_name, employee_email, user_type, is_active)
VALUES 
    ('ADMIN001', 'Emanuel Balderas', 'EmanuelEBalderas@Eaton.com', 'Admin', 1),
    ('ADMIN002', 'Anantha Krishnan', 'AnanthaKrishnan@eaton.com', 'Admin', 1),
    ('ADMIN003', 'Luis Contreras', 'LuisAContreras@Eaton.com', 'Admin', 1);

-- =====================================================
-- 9. PERFORMANCE VIEWS (for common queries)
-- =====================================================

-- View: Trainer's Activities (frequently used in Trainer screen)
CREATE VIEW vw_trainer_activities AS
SELECT 
    wt.*,
    acr.activity_level_2,
    acr.activity_level_3,
    acr.north_star,
    s.site_name,
    e_current.employee_name as current_owner_name,
    e_future.employee_name as future_owner_name
FROM work_transitions wt
INNER JOIN activities_central_repository acr ON wt.activity_id = acr.id
LEFT JOIN sites s ON wt.site_id = s.id
LEFT JOIN employees e_current ON wt.current_owner_id = e_current.id
LEFT JOIN employees e_future ON wt.future_owner_id = e_future.id;

-- View: Trainee's Activities
CREATE VIEW vw_trainee_activities AS
SELECT 
    wt.*,
    acr.activity_level_2,
    acr.activity_level_3,
    acr.north_star,
    s.site_name,
    e_current.employee_name as current_owner_name
FROM work_transitions wt
INNER JOIN activities_central_repository acr ON wt.activity_id = acr.id
LEFT JOIN sites s ON wt.site_id = s.id
LEFT JOIN employees e_current ON wt.current_owner_id = e_current.id;

-- View: Issue Resolution Owner's Issues
CREATE VIEW vw_resolution_owner_issues AS
SELECT 
    il.*,
    acr.activity_level_4,
    s.site_name,
    e.employee_name as resolution_owner_name
FROM issue_log il
LEFT JOIN activities_central_repository acr ON il.activity_id = acr.id
LEFT JOIN sites s ON acr.site_id = s.id
INNER JOIN employees e ON il.resolution_owner_id = e.id;

-- =====================================================
-- END OF SCHEMA
-- =====================================================
