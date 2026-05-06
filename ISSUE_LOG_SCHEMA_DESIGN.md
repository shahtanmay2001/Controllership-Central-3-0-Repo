# Issue Log Schema Design - Routing & Data Collection
**Controllership Central Application**  
**Date:** February 23, 2026

---

## 🎯 Overview

Enhanced Issue Log schema with intelligent routing:
- **Data-related issues** → Route to Data Stewards
- **Technical issues/enhancements** → Route to Development Team
- **Process issues** → Route to Process Owners/PM/TM

---

## 📊 Database Schema

### Table: `issue_log` (Enhanced)

```sql
CREATE TABLE issue_log (
    -- ============================================
    -- PRIMARY IDENTIFICATION
    -- ============================================
    id INT PRIMARY KEY IDENTITY(1,1),
    issue_number NVARCHAR(50) UNIQUE NOT NULL,  -- Auto-generated: ISS-2026-00001
    issue_title NVARCHAR(300) NOT NULL,
    issue_description NVARCHAR(MAX) NOT NULL,
    
    -- ============================================
    -- ISSUE CATEGORIZATION & ROUTING
    -- ============================================
    issue_category NVARCHAR(100) NOT NULL,  -- PRIMARY ROUTING FIELD
    /*
        DATA_QUALITY         → Data Stewards
        DATA_MISSING         → Data Stewards
        DATA_INCORRECT       → Data Stewards
        DATA_DUPLICATE       → Data Stewards
        DATA_SYNC_ERROR      → Data Stewards
        
        SYSTEM_BUG           → Development Team
        SYSTEM_ERROR         → Development Team
        PERFORMANCE_ISSUE    → Development Team
        FEATURE_REQUEST      → Development Team
        ENHANCEMENT          → Development Team
        SYSTEM_ACCESS        → Development Team + IT
        INTEGRATION_ERROR    → Development Team
        
        PROCESS_ISSUE        → Process Owner/PM/TM
        SOP_CLARIFICATION    → Process Owner
        TRAINING_NEEDED      → Training Team
        RESOURCE_ISSUE       → Resource Manager
        ACTIVITY_REASSIGN    → Process Owner/PM
    */
    
    issue_subcategory NVARCHAR(100),  -- More specific classification
    /*
        For DATA issues:
            - Missing Master Data, Incorrect Values, Outdated Information
            - Duplicate Records, Validation Errors, Import Errors
        
        For SYSTEM issues:
            - Application Error, Database Error, API Error
            - UI/UX Issue, Report Error, Export Error
            - Slow Performance, Timeout Issues
        
        For PROCESS issues:
            - Unclear SOP, Missing Documentation, Wrong Ownership
            - Resource Unavailable, Activity Scope Change
    */
    
    -- ============================================
    -- PRIORITY & SEVERITY
    -- ============================================
    priority NVARCHAR(50) NOT NULL DEFAULT 'Medium',
    -- Critical, High, Medium, Low
    
    severity NVARCHAR(50) NOT NULL DEFAULT 'Minor',
    -- Blocker, Major, Minor, Trivial
    
    business_impact NVARCHAR(50),
    -- Critical (SOX/Compliance), High (Financial Impact), Medium, Low
    
    -- ============================================
    -- ACTIVITY/CONTEXT INFORMATION
    -- ============================================
    activity_id INT,  -- FK to activities_central_repository
    data_gathering_id NVARCHAR(100),  -- Activity reference ID
    activity_details_level_4 NVARCHAR(500),
    activity_level_1 NVARCHAR(300),
    activity_level_2 NVARCHAR(300),
    activity_level_3 NVARCHAR(300),
    
    site_code NVARCHAR(50),
    site_name NVARCHAR(200),
    segment NVARCHAR(100),
    region NVARCHAR(100),
    
    project_id INT,  -- FK to projects
    project_name NVARCHAR(200),
    
    work_transition_id INT,  -- FK to work_transitions (if transition-related)
    transition_phase NVARCHAR(100),  -- Phase 1, Phase 2, Phase 3, SOP Hand Off
    
    control_id INT,  -- FK to controls (if SOX control-related)
    is_sox_related BOOLEAN DEFAULT FALSE,
    
    -- ============================================
    -- REQUESTOR INFORMATION
    -- ============================================
    requestor_id INT,  -- FK to employees
    requestor_name NVARCHAR(200) NOT NULL,
    requestor_email NVARCHAR(200) NOT NULL,
    requestor_role NVARCHAR(100),  -- Trainee, Trainer, Process Owner, Manager
    requestor_team NVARCHAR(100),
    requestor_phone NVARCHAR(50),
    
    -- Additional contacts
    trainer_id INT,
    trainer_name NVARCHAR(200),
    trainer_email NVARCHAR(200),
    
    trainee_id INT,
    trainee_name NVARCHAR(200),
    trainee_email NVARCHAR(200),
    
    -- ============================================
    -- ASSIGNMENT & ROUTING (AUTO-ASSIGNED)
    -- ============================================
    assigned_to_group NVARCHAR(100) NOT NULL,
    /*
        AUTO-ASSIGNED BASED ON issue_category:
        - 'Data Stewards' (for DATA_* categories)
        - 'Development Team' (for SYSTEM_*, FEATURE_*, ENHANCEMENT)
        - 'Process Owners' (for PROCESS_*)
        - 'Training Team' (for TRAINING_*)
        - 'IT Support' (for SYSTEM_ACCESS)
    */
    
    assigned_to_id INT,  -- FK to employees (specific person)
    assigned_to_name NVARCHAR(200),
    assigned_to_email NVARCHAR(200),
    assigned_date DATETIME2,
    
    -- Escalation
    escalated_to_id INT,
    escalated_to_name NVARCHAR(200),
    escalated_to_email NVARCHAR(200),
    escalation_date DATETIME2,
    escalation_reason NVARCHAR(MAX),
    is_escalated BOOLEAN DEFAULT FALSE,
    
    -- Management visibility
    pm_id INT,  -- Project Manager
    pm_name NVARCHAR(200),
    pm_email NVARCHAR(200),
    pm_comments NVARCHAR(MAX),
    
    tm_id INT,  -- Transition Manager
    tm_name NVARCHAR(200),
    tm_email NVARCHAR(200),
    tm_comments NVARCHAR(MAX),
    
    -- ============================================
    -- STATUS & WORKFLOW
    -- ============================================
    status NVARCHAR(50) NOT NULL DEFAULT 'Submitted',
    /*
        Submitted → Under Review → Assigned → In Progress 
        → Pending (waiting for info) → Resolved → Verified → Closed
        
        OR: Cancelled, Duplicate, Not Applicable
    */
    
    status_history NVARCHAR(MAX),  -- JSON array of status changes
    
    -- ============================================
    -- DETAILED ISSUE INFORMATION
    -- ============================================
    -- What happened?
    steps_to_reproduce NVARCHAR(MAX),
    expected_behavior NVARCHAR(MAX),
    actual_behavior NVARCHAR(MAX),
    
    -- When did it happen?
    occurrence_date DATETIME2,
    occurrence_frequency NVARCHAR(50),  -- One-time, Intermittent, Always
    
    -- Impact
    affected_users_count INT,
    estimated_hours_lost DECIMAL(10,2),
    financial_impact_amount DECIMAL(15,2),
    compliance_impact NVARCHAR(MAX),
    
    -- Supporting information
    screenshots_attached BOOLEAN DEFAULT FALSE,
    attachment_urls NVARCHAR(MAX),  -- JSON array of file URLs
    error_message NVARCHAR(MAX),
    error_code NVARCHAR(100),
    browser_info NVARCHAR(200),  -- For web issues
    system_info NVARCHAR(MAX),  -- For technical issues
    
    -- ============================================
    -- RESOLUTION INFORMATION
    -- ============================================
    resolution_owner_id INT NOT NULL,
    resolution_owner_name NVARCHAR(200),
    resolution_owner_email NVARCHAR(200),
    
    root_cause NVARCHAR(MAX),
    root_cause_category NVARCHAR(100),
    /*
        - Configuration Error
        - Code Defect
        - Data Quality Issue
        - User Error
        - Process Gap
        - Training Gap
        - External Dependency
    */
    
    resolution_description NVARCHAR(MAX),
    resolution_notes NVARCHAR(MAX),
    
    corrective_action NVARCHAR(MAX),  -- What was done to fix it
    preventive_action NVARCHAR(MAX),  -- How to prevent recurrence
    
    workaround_available BOOLEAN DEFAULT FALSE,
    workaround_description NVARCHAR(MAX),
    
    -- ============================================
    -- TIMELINE & SLA TRACKING
    -- ============================================
    created_date DATETIME2 DEFAULT GETDATE() NOT NULL,
    submitted_date DATETIME2,
    acknowledged_date DATETIME2,  -- When assigned team acknowledges
    started_date DATETIME2,  -- When work begins
    target_resolution_date DATETIME2,  -- Based on SLA
    actual_resolution_date DATETIME2,
    verified_date DATETIME2,  -- When requestor verifies fix
    closed_date DATETIME2,
    
    -- SLA tracking (in hours)
    sla_response_time INT,  -- Expected response time
    actual_response_time INT,  -- Calculated
    sla_resolution_time INT,  -- Expected resolution time
    actual_resolution_time INT,  -- Calculated
    sla_met BOOLEAN,  -- TRUE if resolved within SLA
    sla_breach_reason NVARCHAR(MAX),
    
    -- ============================================
    -- RECURRENCE & RELATED ISSUES
    -- ============================================
    is_recurring BOOLEAN DEFAULT FALSE,
    recurrence_count INT DEFAULT 0,
    related_issue_ids NVARCHAR(MAX),  -- JSON array of related issue IDs
    parent_issue_id INT,  -- If this is a sub-issue
    duplicate_of_issue_id INT,  -- If marked as duplicate
    
    -- ============================================
    -- QUALITY & FOLLOW-UP
    -- ============================================
    resolution_rating INT,  -- 1-5 stars (requestor feedback)
    resolution_feedback NVARCHAR(MAX),
    
    requires_follow_up BOOLEAN DEFAULT FALSE,
    follow_up_date DATE,
    follow_up_notes NVARCHAR(MAX),
    
    lessons_learned NVARCHAR(MAX),
    kb_article_created BOOLEAN DEFAULT FALSE,
    kb_article_url NVARCHAR(500),
    
    -- ============================================
    -- METADATA & AUDIT
    -- ============================================
    created_by NVARCHAR(200) NOT NULL,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_by NVARCHAR(200),
    updated_at DATETIME2,
    resolved_by NVARCHAR(200),
    resolved_at DATETIME2,
    closed_by NVARCHAR(200),
    
    is_active BOOLEAN DEFAULT TRUE,
    is_deleted BOOLEAN DEFAULT FALSE,
    
    -- ============================================
    -- INDEXES FOR PERFORMANCE
    -- ============================================
    INDEX idx_issue_number (issue_number),
    INDEX idx_issue_category (issue_category),
    INDEX idx_assigned_group (assigned_to_group),
    INDEX idx_status (status),
    INDEX idx_priority (priority),
    INDEX idx_severity (severity),
    INDEX idx_requestor_email (requestor_email),
    INDEX idx_assigned_to_email (assigned_to_email),
    INDEX idx_created_date (created_date),
    INDEX idx_activity_id (activity_id),
    INDEX idx_site_code (site_code),
    INDEX idx_sla_met (sla_met),
    INDEX idx_is_escalated (is_escalated),
    INDEX idx_composite_status_priority (status, priority),
    INDEX idx_composite_category_status (issue_category, status),
    
    -- ============================================
    -- FOREIGN KEYS
    -- ============================================
    FOREIGN KEY (activity_id) REFERENCES activities_central_repository(id),
    FOREIGN KEY (work_transition_id) REFERENCES work_transitions(id),
    FOREIGN KEY (project_id) REFERENCES projects(id),
    FOREIGN KEY (control_id) REFERENCES controls(id),
    FOREIGN KEY (requestor_id) REFERENCES employees(id),
    FOREIGN KEY (assigned_to_id) REFERENCES employees(id),
    FOREIGN KEY (resolution_owner_id) REFERENCES employees(id)
);
```

---

## 📝 Information to Collect from Requestors

### **Section 1: Issue Identification (REQUIRED)**

| Field | Description | Required | Example |
|-------|-------------|----------|---------|
| **Issue Title** | Brief summary (max 300 chars) | ✅ Yes | "Cannot access Work Transition module for activity 17442" |
| **Issue Description** | Detailed explanation of the problem | ✅ Yes | Full description with context |
| **Issue Category** | Primary category (dropdown) | ✅ Yes | DATA_INCORRECT, SYSTEM_BUG, PROCESS_ISSUE |
| **Issue Subcategory** | Specific type (auto-populated based on category) | ✅ Yes | "Missing Master Data", "Application Error" |

### **Section 2: Priority & Impact (REQUIRED)**

| Field | Description | Required | Values |
|-------|-------------|----------|--------|
| **Priority** | How urgent is this? | ✅ Yes | Critical, High, Medium, Low |
| **Severity** | Technical impact level | ✅ Yes | Blocker, Major, Minor, Trivial |
| **Business Impact** | Business criticality | ✅ Yes | Critical (SOX), High, Medium, Low |
| **Affected Users** | How many users impacted? | ⚪ Optional | Number |
| **Estimated Hours Lost** | Time wasted due to issue | ⚪ Optional | Hours |

### **Section 3: Context Information (CONDITIONALLY REQUIRED)**

| Field | Description | Required | When |
|-------|-------------|----------|------|
| **Activity ID** | Data Gathering ID | If activity-related | 17442 |
| **Activity Name** | Level 4 activity name | Auto-filled | From activity lookup |
| **Site** | Site code/name | If site-specific | 7210 - GFSS Mumbai |
| **Segment** | Business segment | If activity-related | ES AMERICAS PCS |
| **Project** | Project name | If project-related | PAFA COE Transition |
| **Transition Phase** | Which phase? | If transition issue | Phase 1, Phase 2, SOP Hand Off |
| **Control** | SOX control | If control-related | Control ID/Name |

### **Section 4: Requestor Information (AUTO-FILLED)**

| Field | Description | Source |
|-------|-------------|--------|
| **Requestor Name** | Your name | From login session |
| **Requestor Email** | Your email | From login session |
| **Requestor Role** | Your role | From employee record |
| **Requestor Team** | Your team | From employee record |
| **Phone** | Contact number | Optional user input |

### **Section 5: Detailed Issue Information (CONDITIONAL)**

**For DATA Issues:**
| Field | Description | Example |
|-------|-------------|---------|
| **What data is incorrect?** | Specific field/value | "Owner name shows 'John' but should be 'Jane'" |
| **Expected vs Actual** | What should it be vs what it is | Expected: "Active", Actual: "Inactive" |
| **When was it noticed?** | Date/time | "During month-end checklist on Feb 20" |
| **Can you provide correct data?** | If known | "Correct owner: jane.smith@eaton.com" |

**For SYSTEM/TECHNICAL Issues:**
| Field | Description | Required |
|-------|-------------|----------|
| **Steps to Reproduce** | How to recreate the issue | ✅ Yes |
| **Expected Behavior** | What should happen | ✅ Yes |
| **Actual Behavior** | What actually happens | ✅ Yes |
| **Error Message** | Exact error text | If applicable |
| **Screenshot** | Upload screenshot | Recommended |
| **Browser/System Info** | Tech details | Auto-captured |
| **Occurrence Frequency** | How often? | One-time, Intermittent, Always |

**For PROCESS Issues:**
| Field | Description | Example |
|-------|-------------|---------|
| **Current Process** | How it's done now | "Manual Excel update" |
| **Desired Process** | How it should be | "Automated sync" |
| **SOP Reference** | Document reference | "SOP-2024-045" |
| **Why is this an issue?** | Impact explanation | "Takes 4 hours per week" |

**For ENHANCEMENT Requests:**
| Field | Description | Required |
|-------|-------------|----------|
| **Feature Description** | What do you need? | ✅ Yes |
| **Business Justification** | Why is this needed? | ✅ Yes |
| **Workaround Available?** | Current solution | ⚪ Optional |
| **Expected Benefit** | Time/cost savings | ⚪ Optional |

### **Section 6: Additional Details (OPTIONAL)**

| Field | Description |
|-------|-------------|
| **Attachments** | Screenshots, Excel files, documents |
| **Workaround** | Temporary solution you're using |
| **Previous Issues** | Related issue numbers (if recurrence) |
| **Urgency Reason** | Why this needs fast resolution |
| **Preferred Contact Method** | Email, Teams, Phone |

---

## 🔄 Automatic Routing Logic

### Routing Rules Table

```sql
-- Automatically assign to group based on issue_category
CASE 
    WHEN issue_category IN (
        'DATA_QUALITY',
        'DATA_MISSING', 
        'DATA_INCORRECT',
        'DATA_DUPLICATE',
        'DATA_SYNC_ERROR',
        'DATA_VALIDATION_ERROR'
    ) THEN 'Data Stewards'
    
    WHEN issue_category IN (
        'SYSTEM_BUG',
        'SYSTEM_ERROR',
        'PERFORMANCE_ISSUE',
        'FEATURE_REQUEST',
        'ENHANCEMENT',
        'INTEGRATION_ERROR',
        'API_ERROR',
        'REPORT_ERROR'
    ) THEN 'Development Team'
    
    WHEN issue_category = 'SYSTEM_ACCESS' THEN 'IT Support'
    
    WHEN issue_category IN (
        'PROCESS_ISSUE',
        'SOP_CLARIFICATION',
        'ACTIVITY_REASSIGNMENT',
        'ACTIVITY_NO_LONGER_NEEDED'
    ) THEN 'Process Owners'
    
    WHEN issue_category IN (
        'TRAINING_NEEDED',
        'DOCUMENTATION_ISSUE'
    ) THEN 'Training Team'
    
    WHEN issue_category = 'RESOURCE_ISSUE' THEN 'Resource Management'
    
    ELSE 'Support Team'
END AS assigned_to_group
```

### SLA Matrix (Response & Resolution Times)

| Priority | Response Time | Resolution Time | Assigned Group |
|----------|--------------|-----------------|----------------|
| **Critical** | 1 hour | 4 hours | All Groups |
| **High** | 4 hours | 24 hours | All Groups |
| **Medium** | 8 hours | 3 days | All Groups |
| **Low** | 24 hours | 7 days | All Groups |

**SOX-Related Issues:** Automatically upgraded to High priority

---

## 👥 Team Assignments

### Data Stewards Team
**Responsibilities:**
- Master data quality issues
- Data validation errors
- Missing/incorrect data
- Duplicate records
- Data import/export issues
- Data sync problems

**Team Members:** (to be configured in employees table)
- Data Steward Lead
- Data Analysts
- Data Quality Specialists

### Development Team
**Responsibilities:**
- Application bugs
- System errors
- Performance issues
- Feature requests
- Enhancements
- API/Integration issues
- Technical debt

**Team Members:**
- Development Manager
- Backend Developers
- Frontend Developers
- QA Engineers

### Process Owners
**Responsibilities:**
- Process clarifications
- SOP updates
- Activity ownership changes
- Process improvements
- Workflow issues

**Team Members:**
- Project Managers
- Transition Managers
- Process Excellence Team

---

## 📋 Form Design (Frontend)

### Multi-Step Issue Submission Form

**Step 1: Issue Type Selection**
```
Select Issue Type:
○ Data Issue (incorrect/missing data, duplicates)
○ System/Technical Issue (bugs, errors, performance)
○ Enhancement Request (new features, improvements)
○ Process Issue (SOP, workflow, ownership)
○ Training/Documentation (need help, unclear SOP)
○ Access Issue (system access, permissions)
```

**Step 2: Basic Information**
- Issue Title (required, 300 char limit)
- Issue Description (required, rich text editor)
- Priority (dropdown: Critical/High/Medium/Low)
- Related Activity (search/autocomplete)
- Related Site (dropdown)
- Related Project (dropdown if applicable)

**Step 3: Detailed Information (Dynamic based on Step 1)**
- Shows relevant fields based on issue type selected
- Data Issue → shows data-specific fields
- System Issue → shows technical fields
- Enhancement → shows business justification fields

**Step 4: Attachments & Review**
- Upload files (screenshots, documents)
- Review all entered information
- Submit

---

## 📊 Reporting & Analytics

### Key Metrics Dashboard

1. **Issue Volume**
   - Total issues by category
   - Issues by status
   - Trend over time

2. **Routing Effectiveness**
   - % auto-routed correctly
   - % requiring reassignment
   - Routing accuracy by category

3. **SLA Performance**
   - % issues resolved within SLA
   - Average response time
   - Average resolution time
   - SLA breach reasons

4. **Team Performance**
   - Issues assigned per team
   - Resolution rate by team
   - Average handling time

5. **Quality Metrics**
   - Recurrence rate
   - Reopened issues
   - Customer satisfaction (ratings)
   - Escalation rate

---

## 🔧 Implementation Notes

### Phase 1: Core Issue Log
- Basic issue submission
- Manual routing
- Status tracking

### Phase 2: Intelligent Routing
- Automated assignment based on category
- SLA tracking
- Email notifications

### Phase 3: Advanced Features
- Integration with Activity Management
- Real-time dashboards
- AI-assisted categorization
- Knowledge base integration

---

## 📚 Reference Data

### Issue Categories (Master List)

**DATA Issues:**
- DATA_QUALITY
- DATA_MISSING
- DATA_INCORRECT
- DATA_DUPLICATE
- DATA_SYNC_ERROR
- DATA_VALIDATION_ERROR
- DATA_IMPORT_ERROR
- DATA_EXPORT_ERROR

**SYSTEM Issues:**
- SYSTEM_BUG
- SYSTEM_ERROR
- SYSTEM_CRASH
- PERFORMANCE_ISSUE
- PERFORMANCE_SLOW
- PERFORMANCE_TIMEOUT
- API_ERROR
- INTEGRATION_ERROR
- REPORT_ERROR
- EXPORT_ERROR

**ENHANCEMENT:**
- FEATURE_REQUEST
- ENHANCEMENT
- UI_IMPROVEMENT
- FUNCTIONALITY_ADDITION

**PROCESS:**
- PROCESS_ISSUE
- SOP_CLARIFICATION
- SOP_MISSING
- SOP_OUTDATED
- ACTIVITY_REASSIGNMENT
- ACTIVITY_NO_LONGER_NEEDED
- WORKFLOW_ISSUE

**ACCESS:**
- SYSTEM_ACCESS
- PERMISSION_ISSUE
- AUTHENTICATION_ERROR

**TRAINING:**
- TRAINING_NEEDED
- DOCUMENTATION_ISSUE
- DOCUMENTATION_MISSING

**RESOURCE:**
- RESOURCE_UNAVAILABLE
- RESOURCE_CAPACITY

---

## 📧 Notification Templates

### 1. Issue Submitted (to Requestor)
```
Subject: Issue #{issue_number} Submitted - {issue_title}

Your issue has been submitted successfully.

Issue Number: {issue_number}
Category: {issue_category}
Priority: {priority}
Assigned To: {assigned_to_group}
Expected Response: Within {sla_response_time} hours

We'll notify you when your issue is reviewed.
```

### 2. Issue Assigned (to Resolver)
```
Subject: New Issue Assigned - #{issue_number}

A new issue has been assigned to {assigned_to_group}.

Issue: {issue_title}
Priority: {priority}
Requestor: {requestor_name}
SLA Deadline: {target_resolution_date}

[View Issue] [Accept] [Reassign]
```

### 3. Issue Resolved (to Requestor)
```
Subject: Issue #{issue_number} Resolved

Your issue has been resolved.

Resolution: {resolution_description}

Please verify the fix and close the issue if satisfied.

[Verify & Close] [Reopen Issue]
```

---

**End of Schema Design Document**
