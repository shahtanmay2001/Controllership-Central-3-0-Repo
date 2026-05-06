-- =====================================================
-- Additional Tables for README_COMPREHENSIVE.md
-- Add to existing schema.sql
-- =====================================================

-- User Sessions (for JWT authentication tracking)
CREATE TABLE user_sessions (
    id BIGINT PRIMARY KEY IDENTITY(1,1),
    employee_id INT NOT NULL,
    access_token NVARCHAR(500) NOT NULL,
    refresh_token NVARCHAR(500) NOT NULL,
    access_token_expires DATETIME2 NOT NULL,
    refresh_token_expires DATETIME2 NOT NULL,
    is_active BIT DEFAULT 1,
    ip_address NVARCHAR(50),
    user_agent NVARCHAR(500),
    created_at DATETIME2 DEFAULT GETDATE(),
    last_activity DATETIME2 DEFAULT GETDATE(),
    
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    
    INDEX idx_employee_id (employee_id),
    INDEX idx_access_token (access_token),
    INDEX idx_refresh_token (refresh_token),
    INDEX idx_is_active (is_active),
    INDEX idx_access_token_expires (access_token_expires)
);

-- Background Job Queue (for Celery task tracking)
CREATE TABLE background_job_queue (
    id BIGINT PRIMARY KEY IDENTITY(1,1),
    job_id NVARCHAR(200) UNIQUE NOT NULL, -- Celery task ID
    job_name NVARCHAR(200) NOT NULL, -- e.g., 'sync_to_work_transitions'
    job_type NVARCHAR(100) NOT NULL, -- Synchronization, Excel Processing, Notification, Maintenance
    
    -- Job Parameters
    parameters NVARCHAR(MAX), -- JSON with job parameters
    
    -- Status Tracking
    status NVARCHAR(50) DEFAULT 'PENDING', -- PENDING, RUNNING, SUCCESS, FAILURE, RETRY
    progress INT DEFAULT 0, -- 0-100 percentage
    
    -- Results
    result NVARCHAR(MAX), -- JSON with job result
    error_message NVARCHAR(MAX),
    traceback NVARCHAR(MAX),
    
    -- Timing
    created_at DATETIME2 DEFAULT GETDATE(),
    started_at DATETIME2,
    completed_at DATETIME2,
    retry_count INT DEFAULT 0,
    max_retries INT DEFAULT 3,
    next_retry_at DATETIME2,
    
    -- User Context
    triggered_by NVARCHAR(200), -- Employee email who triggered the job
    
    INDEX idx_job_id (job_id),
    INDEX idx_job_name (job_name),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    INDEX idx_triggered_by (triggered_by),
    INDEX idx_job_type (job_type)
);

-- =====================================================
-- Update existing tables for Celery integration
-- =====================================================

-- Add job tracking to update request tables
ALTER TABLE central_repository_update_requests 
ADD job_id NVARCHAR(200),
    processing_status NVARCHAR(50) DEFAULT 'Pending'; -- Pending, Processing, Completed, Failed

ALTER TABLE work_transition_update_requests 
ADD job_id NVARCHAR(200),
    processing_status NVARCHAR(50) DEFAULT 'Pending';

ALTER TABLE employee_update_requests 
ADD job_id NVARCHAR(200),
    processing_status NVARCHAR(50) DEFAULT 'Pending';

ALTER TABLE sites_update_requests 
ADD job_id NVARCHAR(200),
    processing_status NVARCHAR(50) DEFAULT 'Pending';

ALTER TABLE projects_update_requests 
ADD job_id NVARCHAR(200),
    processing_status NVARCHAR(50) DEFAULT 'Pending';

ALTER TABLE controls_update_requests 
ADD job_id NVARCHAR(200),
    processing_status NVARCHAR(50) DEFAULT 'Pending';

-- =====================================================
-- Views for Job Monitoring Dashboard
-- =====================================================

-- Active Jobs View
CREATE VIEW vw_active_jobs AS
SELECT 
    bjq.id,
    bjq.job_id,
    bjq.job_name,
    bjq.job_type,
    bjq.status,
    bjq.progress,
    bjq.triggered_by,
    bjq.created_at,
    bjq.started_at,
    DATEDIFF(SECOND, bjq.started_at, GETDATE()) as running_seconds
FROM background_job_queue bjq
WHERE bjq.status IN ('PENDING', 'RUNNING', 'RETRY')
    AND bjq.created_at > DATEADD(DAY, -7, GETDATE()); -- Last 7 days

-- Failed Jobs View
CREATE VIEW vw_failed_jobs AS
SELECT 
    bjq.id,
    bjq.job_id,
    bjq.job_name,
    bjq.job_type,
    bjq.error_message,
    bjq.retry_count,
    bjq.triggered_by,
    bjq.created_at,
    bjq.completed_at
FROM background_job_queue bjq
WHERE bjq.status = 'FAILURE'
    AND bjq.created_at > DATEADD(DAY, -30, GETDATE()) -- Last 30 days
ORDER BY bjq.created_at DESC;

-- Job Performance Statistics
CREATE VIEW vw_job_statistics AS
SELECT 
    job_name,
    job_type,
    COUNT(*) as total_executions,
    SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END) as successful,
    SUM(CASE WHEN status = 'FAILURE' THEN 1 ELSE 0 END) as failed,
    AVG(DATEDIFF(SECOND, started_at, completed_at)) as avg_duration_seconds,
    MAX(DATEDIFF(SECOND, started_at, completed_at)) as max_duration_seconds,
    MIN(created_at) as first_run,
    MAX(created_at) as last_run
FROM background_job_queue
WHERE status IN ('SUCCESS', 'FAILURE')
    AND created_at > DATEADD(DAY, -30, GETDATE())
GROUP BY job_name, job_type;

-- =====================================================
-- Stored Procedures for Common Operations
-- =====================================================

-- Clean up old sessions (run daily)
CREATE PROCEDURE sp_cleanup_expired_sessions
AS
BEGIN
    DELETE FROM user_sessions
    WHERE refresh_token_expires < DATEADD(DAY, -7, GETDATE());
END;
GO

-- Clean up old jobs (run weekly)
CREATE PROCEDURE sp_cleanup_old_jobs
AS
BEGIN
    -- Archive completed jobs older than 90 days
    DELETE FROM background_job_queue
    WHERE status IN ('SUCCESS', 'FAILURE')
        AND completed_at < DATEADD(DAY, -90, GETDATE());
END;
GO

-- =====================================================
-- END OF ADDITIONS
-- =====================================================
