-- ============================================
-- ENHANCED ISSUE LOG SCHEMA
-- Controllership Central Application
-- Date: February 23, 2026
-- ============================================

-- Drop existing table if testing
-- DROP TABLE IF EXISTS issue_log;

-- ============================================
-- MAIN ISSUE LOG TABLE
-- ============================================
CREATE TABLE issue_log (
    -- Primary Identification
    id INT PRIMARY KEY IDENTITY(1,1),
    issue_number NVARCHAR(50) UNIQUE NOT NULL,
    issue_title NVARCHAR(300) NOT NULL,
    issue_description NVARCHAR(MAX) NOT NULL,
    
    -- Categorization & Routing
    issue_category NVARCHAR(100) NOT NULL,
    issue_subcategory NVARCHAR(100),
    
    -- Priority & Severity
    priority NVARCHAR(50) NOT NULL DEFAULT 'Medium',
    severity NVARCHAR(50) NOT NULL DEFAULT 'Minor',
    business_impact NVARCHAR(50),
    
    -- Activity Context
    activity_id INT,
    data_gathering_id NVARCHAR(100),
    activity_details_level_4 NVARCHAR(500),
    activity_level_1 NVARCHAR(300),
    activity_level_2 NVARCHAR(300),
    activity_level_3 NVARCHAR(300),
    
    site_code NVARCHAR(50),
    site_name NVARCHAR(200),
    segment NVARCHAR(100),
    region NVARCHAR(100),
    
    project_id INT,
    project_name NVARCHAR(200),
    
    work_transition_id INT,
    transition_phase NVARCHAR(100),
    
    control_id INT,
    is_sox_related BIT DEFAULT 0,
    
    -- Requestor Information
    requestor_id INT,
    requestor_name NVARCHAR(200) NOT NULL,
    requestor_email NVARCHAR(200) NOT NULL,
    requestor_role NVARCHAR(100),
    requestor_team NVARCHAR(100),
    requestor_phone NVARCHAR(50),
    
    trainer_id INT,
    trainer_name NVARCHAR(200),
    trainer_email NVARCHAR(200),
    
    trainee_id INT,
    trainee_name NVARCHAR(200),
    trainee_email NVARCHAR(200),
    
    -- Assignment & Routing
    assigned_to_group NVARCHAR(100) NOT NULL,
    assigned_to_id INT,
    assigned_to_name NVARCHAR(200),
    assigned_to_email NVARCHAR(200),
    assigned_date DATETIME2,
    
    -- Escalation
    escalated_to_id INT,
    escalated_to_name NVARCHAR(200),
    escalated_to_email NVARCHAR(200),
    escalation_date DATETIME2,
    escalation_reason NVARCHAR(MAX),
    is_escalated BIT DEFAULT 0,
    
    -- Management
    pm_id INT,
    pm_name NVARCHAR(200),
    pm_email NVARCHAR(200),
    pm_comments NVARCHAR(MAX),
    
    tm_id INT,
    tm_name NVARCHAR(200),
    tm_email NVARCHAR(200),
    tm_comments NVARCHAR(MAX),
    
    -- Status & Workflow
    status NVARCHAR(50) NOT NULL DEFAULT 'Submitted',
    status_history NVARCHAR(MAX),
    
    -- Detailed Issue Information
    steps_to_reproduce NVARCHAR(MAX),
    expected_behavior NVARCHAR(MAX),
    actual_behavior NVARCHAR(MAX),
    
    occurrence_date DATETIME2,
    occurrence_frequency NVARCHAR(50),
    
    affected_users_count INT,
    estimated_hours_lost DECIMAL(10,2),
    financial_impact_amount DECIMAL(15,2),
    compliance_impact NVARCHAR(MAX),
    
    screenshots_attached BIT DEFAULT 0,
    attachment_urls NVARCHAR(MAX),
    error_message NVARCHAR(MAX),
    error_code NVARCHAR(100),
    browser_info NVARCHAR(200),
    system_info NVARCHAR(MAX),
    
    -- Resolution Information
    resolution_owner_id INT NOT NULL,
    resolution_owner_name NVARCHAR(200),
    resolution_owner_email NVARCHAR(200),
    
    root_cause NVARCHAR(MAX),
    root_cause_category NVARCHAR(100),
    resolution_description NVARCHAR(MAX),
    resolution_notes NVARCHAR(MAX),
    corrective_action NVARCHAR(MAX),
    preventive_action NVARCHAR(MAX),
    
    workaround_available BIT DEFAULT 0,
    workaround_description NVARCHAR(MAX),
    
    -- Timeline & SLA
    created_date DATETIME2 DEFAULT GETDATE() NOT NULL,
    submitted_date DATETIME2,
    acknowledged_date DATETIME2,
    started_date DATETIME2,
    target_resolution_date DATETIME2,
    actual_resolution_date DATETIME2,
    verified_date DATETIME2,
    closed_date DATETIME2,
    
    sla_response_time INT,
    actual_response_time INT,
    sla_resolution_time INT,
    actual_resolution_time INT,
    sla_met BIT,
    sla_breach_reason NVARCHAR(MAX),
    
    -- Recurrence & Related Issues
    is_recurring BIT DEFAULT 0,
    recurrence_count INT DEFAULT 0,
    related_issue_ids NVARCHAR(MAX),
    parent_issue_id INT,
    duplicate_of_issue_id INT,
    
    -- Quality & Follow-up
    resolution_rating INT,
    resolution_feedback NVARCHAR(MAX),
    requires_follow_up BIT DEFAULT 0,
    follow_up_date DATE,
    follow_up_notes NVARCHAR(MAX),
    lessons_learned NVARCHAR(MAX),
    kb_article_created BIT DEFAULT 0,
    kb_article_url NVARCHAR(500),
    
    -- Metadata & Audit
    created_by NVARCHAR(200) NOT NULL,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_by NVARCHAR(200),
    updated_at DATETIME2,
    resolved_by NVARCHAR(200),
    resolved_at DATETIME2,
    closed_by NVARCHAR(200),
    
    is_active BIT DEFAULT 1,
    is_deleted BIT DEFAULT 0
);

-- ============================================
-- INDEXES FOR PERFORMANCE
-- ============================================
CREATE INDEX idx_issue_number ON issue_log(issue_number);
CREATE INDEX idx_issue_category ON issue_log(issue_category);
CREATE INDEX idx_assigned_group ON issue_log(assigned_to_group);
CREATE INDEX idx_status ON issue_log(status);
CREATE INDEX idx_priority ON issue_log(priority);
CREATE INDEX idx_severity ON issue_log(severity);
CREATE INDEX idx_requestor_email ON issue_log(requestor_email);
CREATE INDEX idx_assigned_to_email ON issue_log(assigned_to_email);
CREATE INDEX idx_created_date ON issue_log(created_date);
CREATE INDEX idx_activity_id ON issue_log(activity_id);
CREATE INDEX idx_site_code ON issue_log(site_code);
CREATE INDEX idx_sla_met ON issue_log(sla_met);
CREATE INDEX idx_is_escalated ON issue_log(is_escalated);
CREATE INDEX idx_composite_status_priority ON issue_log(status, priority);
CREATE INDEX idx_composite_category_status ON issue_log(issue_category, status);

-- ============================================
-- FOREIGN KEYS (Uncomment when tables exist)
-- ============================================
/*
ALTER TABLE issue_log ADD CONSTRAINT fk_issue_activity 
    FOREIGN KEY (activity_id) REFERENCES activities_central_repository(id);

ALTER TABLE issue_log ADD CONSTRAINT fk_issue_work_transition 
    FOREIGN KEY (work_transition_id) REFERENCES work_transitions(id);

ALTER TABLE issue_log ADD CONSTRAINT fk_issue_project 
    FOREIGN KEY (project_id) REFERENCES projects(id);

ALTER TABLE issue_log ADD CONSTRAINT fk_issue_control 
    FOREIGN KEY (control_id) REFERENCES controls(id);

ALTER TABLE issue_log ADD CONSTRAINT fk_issue_requestor 
    FOREIGN KEY (requestor_id) REFERENCES employees(id);

ALTER TABLE issue_log ADD CONSTRAINT fk_issue_assigned_to 
    FOREIGN KEY (assigned_to_id) REFERENCES employees(id);

ALTER TABLE issue_log ADD CONSTRAINT fk_issue_resolution_owner 
    FOREIGN KEY (resolution_owner_id) REFERENCES employees(id);
*/

-- ============================================
-- REFERENCE TABLE: Issue Categories
-- ============================================
CREATE TABLE issue_categories (
    id INT PRIMARY KEY IDENTITY(1,1),
    category_code NVARCHAR(100) UNIQUE NOT NULL,
    category_name NVARCHAR(200) NOT NULL,
    category_group NVARCHAR(100) NOT NULL, -- DATA, SYSTEM, PROCESS, etc.
    assigned_to_group NVARCHAR(100) NOT NULL, -- Auto-routing group
    sla_response_hours INT NOT NULL,
    sla_resolution_hours INT NOT NULL,
    description NVARCHAR(MAX),
    is_active BIT DEFAULT 1,
    display_order INT
);

-- Insert issue categories
INSERT INTO issue_categories (category_code, category_name, category_group, assigned_to_group, sla_response_hours, sla_resolution_hours, description, display_order) VALUES
-- DATA Issues
('DATA_QUALITY', 'Data Quality Issue', 'DATA', 'Data Stewards', 8, 48, 'General data quality problems', 10),
('DATA_MISSING', 'Missing Data', 'DATA', 'Data Stewards', 8, 48, 'Required data is missing or not populated', 11),
('DATA_INCORRECT', 'Incorrect Data', 'DATA', 'Data Stewards', 4, 24, 'Data values are wrong or inaccurate', 12),
('DATA_DUPLICATE', 'Duplicate Records', 'DATA', 'Data Stewards', 8, 72, 'Multiple records exist for same entity', 13),
('DATA_SYNC_ERROR', 'Data Synchronization Error', 'DATA', 'Data Stewards', 4, 24, 'Data not syncing between systems', 14),
('DATA_VALIDATION_ERROR', 'Data Validation Error', 'DATA', 'Data Stewards', 4, 24, 'Data failing validation rules', 15),
('DATA_IMPORT_ERROR', 'Data Import Error', 'DATA', 'Data Stewards', 4, 24, 'Error importing data from files', 16),
('DATA_EXPORT_ERROR', 'Data Export Error', 'DATA', 'Data Stewards', 4, 24, 'Error exporting data to files', 17),

-- SYSTEM Issues
('SYSTEM_BUG', 'System Bug', 'SYSTEM', 'Development Team', 4, 48, 'Application defect or bug', 20),
('SYSTEM_ERROR', 'System Error', 'SYSTEM', 'Development Team', 2, 24, 'System error or crash', 21),
('SYSTEM_CRASH', 'System Crash', 'SYSTEM', 'Development Team', 1, 4, 'Application crash or unavailability', 22),
('PERFORMANCE_ISSUE', 'Performance Issue', 'SYSTEM', 'Development Team', 8, 72, 'Slow performance or timeout', 23),
('PERFORMANCE_SLOW', 'Slow Response Time', 'SYSTEM', 'Development Team', 8, 72, 'Pages loading slowly', 24),
('PERFORMANCE_TIMEOUT', 'System Timeout', 'SYSTEM', 'Development Team', 4, 24, 'Operations timing out', 25),
('API_ERROR', 'API Error', 'SYSTEM', 'Development Team', 4, 24, 'API endpoint error', 26),
('INTEGRATION_ERROR', 'Integration Error', 'SYSTEM', 'Development Team', 4, 48, 'External system integration issue', 27),
('REPORT_ERROR', 'Report Error', 'SYSTEM', 'Development Team', 8, 48, 'Report generation error', 28),
('EXPORT_ERROR', 'Export Functionality Error', 'SYSTEM', 'Development Team', 8, 48, 'Error exporting reports', 29),

-- ENHANCEMENT
('FEATURE_REQUEST', 'Feature Request', 'ENHANCEMENT', 'Development Team', 24, 480, 'Request for new feature', 30),
('ENHANCEMENT', 'Enhancement Request', 'ENHANCEMENT', 'Development Team', 24, 480, 'Improvement to existing feature', 31),
('UI_IMPROVEMENT', 'UI/UX Improvement', 'ENHANCEMENT', 'Development Team', 24, 480, 'User interface enhancement', 32),
('FUNCTIONALITY_ADDITION', 'New Functionality', 'ENHANCEMENT', 'Development Team', 24, 480, 'Adding new functionality', 33),

-- PROCESS
('PROCESS_ISSUE', 'Process Issue', 'PROCESS', 'Process Owners', 8, 72, 'Business process problem', 40),
('SOP_CLARIFICATION', 'SOP Clarification Needed', 'PROCESS', 'Process Owners', 8, 48, 'SOP documentation unclear', 41),
('SOP_MISSING', 'Missing SOP', 'PROCESS', 'Process Owners', 8, 72, 'SOP documentation not available', 42),
('SOP_OUTDATED', 'Outdated SOP', 'PROCESS', 'Process Owners', 8, 72, 'SOP needs to be updated', 43),
('ACTIVITY_REASSIGNMENT', 'Activity Reassignment', 'PROCESS', 'Process Owners', 8, 48, 'Activity ownership needs to change', 44),
('ACTIVITY_NO_LONGER_NEEDED', 'Activity No Longer Needed', 'PROCESS', 'Process Owners', 8, 48, 'Activity should be removed', 45),
('WORKFLOW_ISSUE', 'Workflow Issue', 'PROCESS', 'Process Owners', 8, 72, 'Workflow or approval issue', 46),

-- ACCESS
('SYSTEM_ACCESS', 'System Access Issue', 'ACCESS', 'IT Support', 4, 24, 'Cannot access system or module', 50),
('PERMISSION_ISSUE', 'Permission Issue', 'ACCESS', 'IT Support', 4, 24, 'Insufficient permissions', 51),
('AUTHENTICATION_ERROR', 'Authentication Error', 'ACCESS', 'IT Support', 2, 8, 'Login or authentication problem', 52),

-- TRAINING
('TRAINING_NEEDED', 'Training Needed', 'TRAINING', 'Training Team', 24, 120, 'Need training on functionality', 60),
('DOCUMENTATION_ISSUE', 'Documentation Issue', 'TRAINING', 'Training Team', 24, 72, 'Documentation problem', 61),
('DOCUMENTATION_MISSING', 'Missing Documentation', 'TRAINING', 'Training Team', 24, 72, 'Documentation not available', 62),

-- RESOURCE
('RESOURCE_UNAVAILABLE', 'Resource Unavailable', 'RESOURCE', 'Resource Management', 24, 120, 'Resource not available', 70),
('RESOURCE_CAPACITY', 'Resource Capacity Issue', 'RESOURCE', 'Resource Management', 24, 120, 'Insufficient resource capacity', 71);

-- ============================================
-- REFERENCE TABLE: Issue Subcategories
-- ============================================
CREATE TABLE issue_subcategories (
    id INT PRIMARY KEY IDENTITY(1,1),
    category_code NVARCHAR(100) NOT NULL,
    subcategory_code NVARCHAR(100) NOT NULL,
    subcategory_name NVARCHAR(200) NOT NULL,
    description NVARCHAR(MAX),
    is_active BIT DEFAULT 1,
    display_order INT,
    FOREIGN KEY (category_code) REFERENCES issue_categories(category_code)
);

-- Insert subcategories for DATA issues
INSERT INTO issue_subcategories (category_code, subcategory_code, subcategory_name, description, display_order) VALUES
('DATA_INCORRECT', 'INCORRECT_MASTER_DATA', 'Incorrect Master Data', 'Master data values are incorrect', 1),
('DATA_INCORRECT', 'INCORRECT_ACTIVITY_DATA', 'Incorrect Activity Data', 'Activity information is wrong', 2),
('DATA_INCORRECT', 'INCORRECT_OWNERSHIP', 'Incorrect Ownership', 'Owner or assignee is wrong', 3),
('DATA_MISSING', 'MISSING_MASTER_DATA', 'Missing Master Data', 'Master data not populated', 4),
('DATA_MISSING', 'MISSING_REQUIRED_FIELDS', 'Missing Required Fields', 'Required fields are empty', 5);

-- Insert subcategories for SYSTEM issues
INSERT INTO issue_subcategories (category_code, subcategory_code, subcategory_name, description, display_order) VALUES
('SYSTEM_BUG', 'UI_BUG', 'User Interface Bug', 'Problem with UI display or behavior', 10),
('SYSTEM_BUG', 'CALCULATION_ERROR', 'Calculation Error', 'Incorrect calculations', 11),
('SYSTEM_BUG', 'WORKFLOW_BUG', 'Workflow Bug', 'Workflow not working correctly', 12),
('SYSTEM_ERROR', 'DATABASE_ERROR', 'Database Error', 'Database operation failed', 13),
('SYSTEM_ERROR', 'APPLICATION_ERROR', 'Application Error', 'Application threw an error', 14);

-- ============================================
-- STORED PROCEDURE: Auto-assign issue to group
-- ============================================
CREATE OR ALTER PROCEDURE sp_auto_assign_issue
    @issue_id INT
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @category NVARCHAR(100);
    DECLARE @assigned_group NVARCHAR(100);
    DECLARE @sla_response_hours INT;
    DECLARE @sla_resolution_hours INT;
    DECLARE @target_date DATETIME2;
    
    -- Get category and routing info
    SELECT 
        @category = il.issue_category,
        @assigned_group = ic.assigned_to_group,
        @sla_response_hours = ic.sla_response_hours,
        @sla_resolution_hours = ic.sla_resolution_hours
    FROM issue_log il
    INNER JOIN issue_categories ic ON il.issue_category = ic.category_code
    WHERE il.id = @issue_id;
    
    -- Calculate target resolution date
    SET @target_date = DATEADD(HOUR, @sla_resolution_hours, GETDATE());
    
    -- Update issue with routing information
    UPDATE issue_log
    SET 
        assigned_to_group = @assigned_group,
        assigned_date = GETDATE(),
        sla_response_time = @sla_response_hours,
        sla_resolution_time = @sla_resolution_hours,
        target_resolution_date = @target_date,
        status = 'Assigned',
        submitted_date = GETDATE(),
        updated_at = GETDATE()
    WHERE id = @issue_id;
    
    -- Log status change
    INSERT INTO issue_log_history (issue_id, status_from, status_to, changed_by, changed_at, notes)
    VALUES (@issue_id, 'Submitted', 'Assigned', 'SYSTEM', GETDATE(), 'Auto-assigned to ' + @assigned_group);
    
END;
GO

-- ============================================
-- STORED PROCEDURE: Calculate SLA status
-- ============================================
CREATE OR ALTER PROCEDURE sp_calculate_sla_status
    @issue_id INT
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @created_date DATETIME2;
    DECLARE @acknowledged_date DATETIME2;
    DECLARE @actual_resolution_date DATETIME2;
    DECLARE @sla_response_hours INT;
    DECLARE @sla_resolution_hours INT;
    DECLARE @actual_response_hours INT;
    DECLARE @actual_resolution_hours INT;
    DECLARE @sla_met BIT;
    
    -- Get issue dates and SLA
    SELECT 
        @created_date = created_date,
        @acknowledged_date = acknowledged_date,
        @actual_resolution_date = actual_resolution_date,
        @sla_response_hours = sla_response_time,
        @sla_resolution_hours = sla_resolution_time
    FROM issue_log
    WHERE id = @issue_id;
    
    -- Calculate actual response time (in hours)
    IF @acknowledged_date IS NOT NULL
        SET @actual_response_hours = DATEDIFF(HOUR, @created_date, @acknowledged_date);
    
    -- Calculate actual resolution time (in hours)
    IF @actual_resolution_date IS NOT NULL
        SET @actual_resolution_hours = DATEDIFF(HOUR, @created_date, @actual_resolution_date);
    
    -- Determine if SLA was met
    IF @actual_resolution_hours IS NOT NULL
    BEGIN
        IF @actual_resolution_hours <= @sla_resolution_hours
            SET @sla_met = 1;
        ELSE
            SET @sla_met = 0;
    END
    
    -- Update issue with SLA calculations
    UPDATE issue_log
    SET 
        actual_response_time = @actual_response_hours,
        actual_resolution_time = @actual_resolution_hours,
        sla_met = @sla_met,
        updated_at = GETDATE()
    WHERE id = @issue_id;
    
END;
GO

-- ============================================
-- TABLE: Issue Log History (for audit trail)
-- ============================================
CREATE TABLE issue_log_history (
    id INT PRIMARY KEY IDENTITY(1,1),
    issue_id INT NOT NULL,
    status_from NVARCHAR(50),
    status_to NVARCHAR(50),
    assigned_from NVARCHAR(200),
    assigned_to NVARCHAR(200),
    changed_by NVARCHAR(200) NOT NULL,
    changed_at DATETIME2 DEFAULT GETDATE(),
    notes NVARCHAR(MAX),
    FOREIGN KEY (issue_id) REFERENCES issue_log(id)
);

CREATE INDEX idx_history_issue_id ON issue_log_history(issue_id);
CREATE INDEX idx_history_changed_at ON issue_log_history(changed_at);

-- ============================================
-- TABLE: Issue Comments/Updates
-- ============================================
CREATE TABLE issue_comments (
    id INT PRIMARY KEY IDENTITY(1,1),
    issue_id INT NOT NULL,
    comment_type NVARCHAR(50) DEFAULT 'Comment', -- Comment, Internal Note, Status Update
    comment_text NVARCHAR(MAX) NOT NULL,
    is_internal BIT DEFAULT 0, -- Internal notes not visible to requestor
    commented_by NVARCHAR(200) NOT NULL,
    commented_at DATETIME2 DEFAULT GETDATE(),
    attachment_url NVARCHAR(500),
    FOREIGN KEY (issue_id) REFERENCES issue_log(id)
);

CREATE INDEX idx_comments_issue_id ON issue_comments(issue_id);
CREATE INDEX idx_comments_date ON issue_comments(commented_at);

-- ============================================
-- VIEW: Issue Dashboard View
-- ============================================
CREATE OR ALTER VIEW vw_issue_dashboard AS
SELECT 
    il.id,
    il.issue_number,
    il.issue_title,
    il.issue_category,
    ic.category_name,
    ic.category_group,
    il.priority,
    il.severity,
    il.status,
    il.assigned_to_group,
    il.assigned_to_name,
    il.requestor_name,
    il.requestor_email,
    il.created_date,
    il.target_resolution_date,
    il.actual_resolution_date,
    il.sla_met,
    il.is_escalated,
    il.is_sox_related,
    DATEDIFF(HOUR, il.created_date, COALESCE(il.actual_resolution_date, GETDATE())) as age_hours,
    CASE 
        WHEN il.status IN ('Resolved', 'Closed') THEN 'Closed'
        WHEN il.target_resolution_date < GETDATE() THEN 'Overdue'
        WHEN DATEADD(HOUR, -24, il.target_resolution_date) < GETDATE() THEN 'Due Soon'
        ELSE 'On Track'
    END as deadline_status
FROM issue_log il
INNER JOIN issue_categories ic ON il.issue_category = ic.category_code
WHERE il.is_deleted = 0;
GO

-- ============================================
-- FUNCTION: Generate Issue Number
-- ============================================
CREATE OR ALTER FUNCTION fn_generate_issue_number()
RETURNS NVARCHAR(50)
AS
BEGIN
    DECLARE @year INT = YEAR(GETDATE());
    DECLARE @next_num INT;
    
    SELECT @next_num = COALESCE(MAX(CAST(RIGHT(issue_number, 5) AS INT)), 0) + 1
    FROM issue_log
    WHERE issue_number LIKE 'ISS-' + CAST(@year AS NVARCHAR) + '-%';
    
    RETURN 'ISS-' + CAST(@year AS NVARCHAR) + '-' + RIGHT('00000' + CAST(@next_num AS NVARCHAR), 5);
END;
GO

-- ============================================
-- TRIGGER: Auto-generate issue number
-- ============================================
CREATE OR ALTER TRIGGER trg_issue_log_generate_number
ON issue_log
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    
    UPDATE il
    SET issue_number = dbo.fn_generate_issue_number()
    FROM issue_log il
    INNER JOIN inserted i ON il.id = i.id
    WHERE il.issue_number IS NULL OR il.issue_number = '';
END;
GO

-- ============================================
-- Sample Data for Testing
-- ============================================
/*
INSERT INTO issue_log (
    issue_title, issue_description, issue_category, priority, severity,
    requestor_name, requestor_email, assigned_to_group, resolution_owner_id,
    created_by
) VALUES (
    'Cannot access Work Transition module',
    'When I click on Work Transitions in the menu, I get a 404 error page.',
    'SYSTEM_ACCESS',
    'High',
    'Major',
    'John Smith',
    'john.smith@eaton.com',
    'IT Support',
    1,
    'john.smith@eaton.com'
);

EXEC sp_auto_assign_issue @issue_id = 1;
*/

-- ============================================
-- End of Script
-- ============================================
