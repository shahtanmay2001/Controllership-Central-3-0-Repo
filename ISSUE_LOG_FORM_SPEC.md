# Issue Log Form Specification
**Controllership Central - Frontend Implementation Guide**  
**Date:** February 23, 2026

---

## 🎯 Overview

This document provides detailed specifications for implementing the Issue Log submission and management forms.

---

## 📝 Form 1: Issue Submission Form

### Form Type: Multi-Step Wizard

**URL:** `/issues/new`  
**Layout:** Bootstrap 5 modal or full-page form  
**Steps:** 4 progressive steps with validation

---

### Step 1: Issue Type Selection

**Title:** "What type of issue are you reporting?"

**Layout:** Card-based selection (radio buttons styled as cards)

```html
<div class="issue-type-selector">
    <div class="row">
        <div class="col-md-6 col-lg-4">
            <label class="issue-type-card">
                <input type="radio" name="issue_type" value="DATA" required>
                <div class="card">
                    <div class="card-body text-center">
                        <i class="bi bi-database icon-large text-primary"></i>
                        <h5>Data Issue</h5>
                        <p class="text-muted">Incorrect, missing, or duplicate data</p>
                    </div>
                </div>
            </label>
        </div>
        
        <div class="col-md-6 col-lg-4">
            <label class="issue-type-card">
                <input type="radio" name="issue_type" value="SYSTEM" required>
                <div class="card">
                    <div class="card-body text-center">
                        <i class="bi bi-bug icon-large text-danger"></i>
                        <h5>System/Technical Issue</h5>
                        <p class="text-muted">Bugs, errors, or performance problems</p>
                    </div>
                </div>
            </label>
        </div>
        
        <div class="col-md-6 col-lg-4">
            <label class="issue-type-card">
                <input type="radio" name="issue_type" value="ENHANCEMENT" required>
                <div class="card">
                    <div class="card-body text-center">
                        <i class="bi bi-lightbulb icon-large text-success"></i>
                        <h5>Enhancement Request</h5>
                        <p class="text-muted">New features or improvements</p>
                    </div>
                </div>
            </label>
        </div>
        
        <div class="col-md-6 col-lg-4">
            <label class="issue-type-card">
                <input type="radio" name="issue_type" value="PROCESS" required>
                <div class="card">
                    <div class="card-body text-center">
                        <i class="bi bi-diagram-3 icon-large text-info"></i>
                        <h5>Process Issue</h5>
                        <p class="text-muted">SOP, workflow, or ownership issues</p>
                    </div>
                </div>
            </label>
        </div>
        
        <div class="col-md-6 col-lg-4">
            <label class="issue-type-card">
                <input type="radio" name="issue_type" value="TRAINING" required>
                <div class="card">
                    <div class="card-body text-center">
                        <i class="bi bi-book icon-large text-warning"></i>
                        <h5>Training/Documentation</h5>
                        <p class="text-muted">Need help or unclear documentation</p>
                    </div>
                </div>
            </label>
        </div>
        
        <div class="col-md-6 col-lg-4">
            <label class="issue-type-card">
                <input type="radio" name="issue_type" value="ACCESS" required>
                <div class="card">
                    <div class="card-body text-center">
                        <i class="bi bi-key icon-large text-secondary"></i>
                        <h5>Access Issue</h5>
                        <p class="text-muted">System access or permissions</p>
                    </div>
                </div>
            </label>
        </div>
    </div>
</div>
```

**Validation:**
- At least one type must be selected
- Show red border if user tries to proceed without selection

**Next Button:** Enabled only after selection

---

### Step 2: Basic Information

**Title:** "Tell us about the issue"

**Fields:**

#### 2.1 Issue Title (Required)
```html
<div class="mb-3">
    <label class="form-label">
        Issue Title <span class="text-danger">*</span>
        <small class="text-muted">(Brief summary - max 300 characters)</small>
    </label>
    <input type="text" 
           class="form-control" 
           id="issue_title" 
           name="issue_title" 
           maxlength="300" 
           required
           placeholder="e.g., Cannot access Work Transition module for activity 17442">
    <div class="form-text">
        <span id="title_char_count">0</span>/300 characters
    </div>
</div>
```

#### 2.2 Issue Category (Required)
```html
<div class="mb-3">
    <label class="form-label">
        Issue Category <span class="text-danger">*</span>
    </label>
    <select class="form-select" id="issue_category" name="issue_category" required>
        <option value="">-- Select Category --</option>
        <!-- Dynamically populated based on Step 1 selection -->
        <!-- If DATA selected in Step 1: -->
        <option value="DATA_MISSING">Missing Data</option>
        <option value="DATA_INCORRECT">Incorrect Data</option>
        <option value="DATA_DUPLICATE">Duplicate Records</option>
        <option value="DATA_SYNC_ERROR">Data Synchronization Error</option>
        <option value="DATA_VALIDATION_ERROR">Data Validation Error</option>
        <!-- etc. -->
    </select>
    <div class="form-text">
        Will be routed to: <strong id="routing_group"></strong>
    </div>
</div>
```

**JavaScript Logic:**
```javascript
$('#issue_category').on('change', function() {
    const category = $(this).val();
    const routingRules = {
        'DATA_MISSING': 'Data Stewards',
        'DATA_INCORRECT': 'Data Stewards',
        'SYSTEM_BUG': 'Development Team',
        'SYSTEM_ERROR': 'Development Team',
        'FEATURE_REQUEST': 'Development Team',
        'ENHANCEMENT': 'Development Team',
        'PROCESS_ISSUE': 'Process Owners',
        'SYSTEM_ACCESS': 'IT Support',
        'TRAINING_NEEDED': 'Training Team'
    };
    $('#routing_group').text(routingRules[category] || 'Support Team');
    
    // Show/hide subcategories
    loadSubcategories(category);
});
```

#### 2.3 Issue Subcategory (Conditional)
```html
<div class="mb-3" id="subcategory_container" style="display:none;">
    <label class="form-label">Issue Subcategory</label>
    <select class="form-select" id="issue_subcategory" name="issue_subcategory">
        <option value="">-- Select Subcategory --</option>
    </select>
</div>
```

#### 2.4 Issue Description (Required)
```html
<div class="mb-3">
    <label class="form-label">
        Issue Description <span class="text-danger">*</span>
        <small class="text-muted">(Provide detailed information)</small>
    </label>
    <textarea class="form-control" 
              id="issue_description" 
              name="issue_description" 
              rows="6" 
              required
              placeholder="Please describe the issue in detail. Include what you were trying to do, what happened, and any error messages you received."></textarea>
</div>
```

#### 2.5 Priority (Required)
```html
<div class="mb-3">
    <label class="form-label">
        Priority <span class="text-danger">*</span>
    </label>
    <div class="btn-group" role="group">
        <input type="radio" class="btn-check" name="priority" id="priority_critical" value="Critical">
        <label class="btn btn-outline-danger" for="priority_critical">
            <i class="bi bi-exclamation-triangle-fill"></i> Critical
        </label>
        
        <input type="radio" class="btn-check" name="priority" id="priority_high" value="High">
        <label class="btn btn-outline-warning" for="priority_high">
            <i class="bi bi-exclamation-circle"></i> High
        </label>
        
        <input type="radio" class="btn-check" name="priority" id="priority_medium" value="Medium" checked>
        <label class="btn btn-outline-info" for="priority_medium">
            <i class="bi bi-dash-circle"></i> Medium
        </label>
        
        <input type="radio" class="btn-check" name="priority" id="priority_low" value="Low">
        <label class="btn btn-outline-secondary" for="priority_low">
            <i class="bi bi-info-circle"></i> Low
        </label>
    </div>
    
    <div class="form-text mt-2">
        <small>
            <strong>Critical:</strong> System down, SOX impact, blocking work<br>
            <strong>High:</strong> Major functionality affected, many users impacted<br>
            <strong>Medium:</strong> Moderate impact, workaround available<br>
            <strong>Low:</strong> Minor issue, minimal impact
        </small>
    </div>
</div>
```

#### 2.6 Severity (Required)
```html
<div class="mb-3">
    <label class="form-label">
        Severity <span class="text-danger">*</span>
    </label>
    <select class="form-select" id="severity" name="severity" required>
        <option value="Minor" selected>Minor - Small issue with easy workaround</option>
        <option value="Major">Major - Significant problem affecting work</option>
        <option value="Blocker">Blocker - Cannot proceed with work</option>
        <option value="Trivial">Trivial - Cosmetic or very minor issue</option>
    </select>
</div>
```

---

### Step 3: Context & Details (Dynamic based on issue type)

**Title:** "Provide additional details"

#### 3.1 Activity Context (Always shown, optional)
```html
<div class="card mb-3">
    <div class="card-header">
        <h6 class="mb-0">Related Activity (Optional)</h6>
    </div>
    <div class="card-body">
        <div class="mb-3">
            <label class="form-label">Activity / Data Gathering ID</label>
            <input type="text" 
                   class="form-control typeahead" 
                   id="activity_search" 
                   placeholder="Search by Activity ID or Name">
            <div class="form-text">Start typing to search activities</div>
        </div>
        
        <div id="selected_activity" style="display:none;">
            <div class="alert alert-info">
                <strong>Selected Activity:</strong><br>
                <span id="activity_details"></span>
            </div>
            <button type="button" class="btn btn-sm btn-outline-secondary" onclick="clearActivity()">
                <i class="bi bi-x"></i> Clear Selection
            </button>
        </div>
        
        <input type="hidden" id="activity_id" name="activity_id">
        <input type="hidden" id="data_gathering_id" name="data_gathering_id">
    </div>
</div>
```

#### 3.2 For DATA Issues (shown if DATA type selected)
```html
<div class="card mb-3" id="data_details" style="display:none;">
    <div class="card-header bg-primary text-white">
        <h6 class="mb-0">Data Issue Details</h6>
    </div>
    <div class="card-body">
        <div class="mb-3">
            <label class="form-label">What data is incorrect/missing?</label>
            <input type="text" class="form-control" name="data_field_affected" 
                   placeholder="e.g., Current Owner, Site Name, Activity Level 3">
        </div>
        
        <div class="row">
            <div class="col-md-6 mb-3">
                <label class="form-label">Expected Value</label>
                <input type="text" class="form-control" name="expected_value" 
                       placeholder="What it should be">
            </div>
            <div class="col-md-6 mb-3">
                <label class="form-label">Actual Value</label>
                <input type="text" class="form-control" name="actual_value" 
                       placeholder="What it currently shows">
            </div>
        </div>
        
        <div class="mb-3">
            <label class="form-label">Do you know the correct data?</label>
            <textarea class="form-control" name="correct_data_info" rows="3" 
                      placeholder="If you know what the correct data should be, please provide it here"></textarea>
        </div>
        
        <div class="mb-3">
            <label class="form-label">How many records are affected?</label>
            <select class="form-select" name="affected_records_count">
                <option value="1">Single record</option>
                <option value="5">Few (2-5 records)</option>
                <option value="20">Several (6-20 records)</option>
                <option value="50">Many (21-50 records)</option>
                <option value="100+">Mass update needed (50+ records)</option>
            </select>
        </div>
    </div>
</div>
```

#### 3.3 For SYSTEM Issues (shown if SYSTEM type selected)
```html
<div class="card mb-3" id="system_details" style="display:none;">
    <div class="card-header bg-danger text-white">
        <h6 class="mb-0">System/Technical Issue Details</h6>
    </div>
    <div class="card-body">
        <div class="mb-3">
            <label class="form-label">Steps to Reproduce <span class="text-danger">*</span></label>
            <textarea class="form-control" name="steps_to_reproduce" rows="4" 
                      placeholder="1. Go to Activities page&#10;2. Click on 'View' button&#10;3. Error appears"></textarea>
            <div class="form-text">Please number the steps</div>
        </div>
        
        <div class="mb-3">
            <label class="form-label">What did you expect to happen?</label>
            <textarea class="form-control" name="expected_behavior" rows="2" 
                      placeholder="Activity details should be displayed"></textarea>
        </div>
        
        <div class="mb-3">
            <label class="form-label">What actually happened?</label>
            <textarea class="form-control" name="actual_behavior" rows="2" 
                      placeholder="Got a 404 error page"></textarea>
        </div>
        
        <div class="mb-3">
            <label class="form-label">Error Message (if any)</label>
            <textarea class="form-control" name="error_message" rows="2" 
                      placeholder="Copy and paste the exact error message"></textarea>
        </div>
        
        <div class="mb-3">
            <label class="form-label">How often does this occur?</label>
            <select class="form-select" name="occurrence_frequency">
                <option value="Always">Always - Every time I try</option>
                <option value="Intermittent">Intermittent - Sometimes works, sometimes doesn't</option>
                <option value="One-time">One-time - Only happened once</option>
            </select>
        </div>
        
        <div class="row">
            <div class="col-md-6 mb-3">
                <label class="form-label">Browser</label>
                <input type="text" class="form-control" id="browser_info" name="browser_info" readonly>
            </div>
            <div class="col-md-6 mb-3">
                <label class="form-label">When did this occur?</label>
                <input type="datetime-local" class="form-control" name="occurrence_date">
            </div>
        </div>
    </div>
</div>
```

#### 3.4 For ENHANCEMENT Requests
```html
<div class="card mb-3" id="enhancement_details" style="display:none;">
    <div class="card-header bg-success text-white">
        <h6 class="mb-0">Enhancement Request Details</h6>
    </div>
    <div class="card-body">
        <div class="mb-3">
            <label class="form-label">Feature Description <span class="text-danger">*</span></label>
            <textarea class="form-control" name="feature_description" rows="4" 
                      placeholder="Describe the feature or enhancement you'd like to see"></textarea>
        </div>
        
        <div class="mb-3">
            <label class="form-label">Business Justification <span class="text-danger">*</span></label>
            <textarea class="form-control" name="business_justification" rows="3" 
                      placeholder="Why is this enhancement needed? What problem does it solve?"></textarea>
        </div>
        
        <div class="mb-3">
            <label class="form-label">Expected Benefits</label>
            <textarea class="form-control" name="expected_benefits" rows="2" 
                      placeholder="e.g., Save 5 hours per week, Reduce errors, Improve user experience"></textarea>
        </div>
        
        <div class="mb-3">
            <label class="form-label">Current Workaround</label>
            <textarea class="form-control" name="workaround_description" rows="2" 
                      placeholder="How do you currently accomplish this task?"></textarea>
        </div>
        
        <div class="mb-3">
            <label class="form-label">How many users would benefit?</label>
            <input type="number" class="form-control" name="affected_users_count" 
                   placeholder="Approximate number">
        </div>
    </div>
</div>
```

#### 3.5 For PROCESS Issues
```html
<div class="card mb-3" id="process_details" style="display:none;">
    <div class="card-header bg-info text-white">
        <h6 class="mb-0">Process Issue Details</h6>
    </div>
    <div class="card-body">
        <div class="mb-3">
            <label class="form-label">Current Process</label>
            <textarea class="form-control" name="current_process" rows="3" 
                      placeholder="Describe how the process currently works"></textarea>
        </div>
        
        <div class="mb-3">
            <label class="form-label">What needs to change?</label>
            <textarea class="form-control" name="desired_process" rows="3" 
                      placeholder="Describe the desired process or clarification needed"></textarea>
        </div>
        
        <div class="mb-3">
            <label class="form-label">SOP Reference (if applicable)</label>
            <input type="text" class="form-control" name="sop_reference" 
                   placeholder="SOP number or document name">
        </div>
        
        <div class="mb-3">
            <label class="form-label">Impact of Current Process</label>
            <textarea class="form-control" name="process_impact" rows="2" 
                      placeholder="Why is this a problem? How does it affect work?"></textarea>
        </div>
    </div>
</div>
```

#### 3.6 Impact Assessment (Always shown)
```html
<div class="card mb-3">
    <div class="card-header">
        <h6 class="mb-0">Impact Assessment</h6>
    </div>
    <div class="card-body">
        <div class="mb-3">
            <label class="form-label">Business Impact</label>
            <select class="form-select" name="business_impact">
                <option value="Low">Low - Minimal business impact</option>
                <option value="Medium">Medium - Moderate impact on work</option>
                <option value="High">High - Significant financial or operational impact</option>
                <option value="Critical">Critical (SOX/Compliance) - Regulatory or audit concern</option>
            </select>
        </div>
        
        <div class="row">
            <div class="col-md-6 mb-3">
                <label class="form-label">Estimated Hours Lost</label>
                <input type="number" class="form-control" name="estimated_hours_lost" 
                       step="0.5" placeholder="Hours per week/month">
            </div>
            <div class="col-md-6 mb-3">
                <label class="form-label">Number of Users Affected</label>
                <input type="number" class="form-control" name="affected_users_count" 
                       placeholder="Approximate">
            </div>
        </div>
        
        <div class="form-check">
            <input class="form-check-input" type="checkbox" id="is_sox_related" name="is_sox_related">
            <label class="form-check-label" for="is_sox_related">
                This issue is related to SOX controls
            </label>
        </div>
    </div>
</div>
```

---

### Step 4: Review & Submit

**Title:** "Review and submit your issue"

#### 4.1 File Attachments
```html
<div class="card mb-3">
    <div class="card-header">
        <h6 class="mb-0">Attachments (Optional)</h6>
    </div>
    <div class="card-body">
        <div class="mb-3">
            <label class="form-label">Upload Screenshots or Documents</label>
            <input type="file" 
                   class="form-control" 
                   id="attachments" 
                   name="attachments" 
                   multiple 
                   accept=".png,.jpg,.jpeg,.pdf,.xlsx,.docx">
            <div class="form-text">
                Max 5 files, 10MB each. Supported: Images, PDF, Excel, Word
            </div>
        </div>
        
        <div id="attachment_preview"></div>
    </div>
</div>
```

#### 4.2 Issue Summary (Read-only review)
```html
<div class="card mb-3">
    <div class="card-header bg-light">
        <h6 class="mb-0">Issue Summary</h6>
    </div>
    <div class="card-body">
        <dl class="row">
            <dt class="col-sm-3">Type:</dt>
            <dd class="col-sm-9" id="review_type"></dd>
            
            <dt class="col-sm-3">Category:</dt>
            <dd class="col-sm-9" id="review_category"></dd>
            
            <dt class="col-sm-3">Title:</dt>
            <dd class="col-sm-9" id="review_title"></dd>
            
            <dt class="col-sm-3">Priority:</dt>
            <dd class="col-sm-9" id="review_priority"></dd>
            
            <dt class="col-sm-3">Will be routed to:</dt>
            <dd class="col-sm-9">
                <span class="badge bg-primary" id="review_routing"></span>
            </dd>
            
            <dt class="col-sm-3">Expected SLA:</dt>
            <dd class="col-sm-9" id="review_sla"></dd>
        </dl>
        
        <button type="button" class="btn btn-sm btn-outline-secondary" onclick="editIssue()">
            <i class="bi bi-pencil"></i> Edit Issue
        </button>
    </div>
</div>
```

#### 4.3 Submit Buttons
```html
<div class="d-flex justify-content-between">
    <button type="button" class="btn btn-outline-secondary" onclick="previousStep()">
        <i class="bi bi-arrow-left"></i> Back
    </button>
    
    <div>
        <button type="button" class="btn btn-outline-danger" onclick="cancelForm()">
            Cancel
        </button>
        <button type="submit" class="btn btn-primary">
            <i class="bi bi-check-circle"></i> Submit Issue
        </button>
    </div>
</div>
```

---

## 📊 Form 2: Issue List/Management Page

### Layout: DataTable with Filters

```html
<div class="container-fluid">
    <!-- Filters -->
    <div class="card mb-3">
        <div class="card-body">
            <div class="row g-3">
                <div class="col-md-3">
                    <label class="form-label">Status</label>
                    <select class="form-select" id="filter_status">
                        <option value="">All Statuses</option>
                        <option value="Submitted">Submitted</option>
                        <option value="Assigned">Assigned</option>
                        <option value="In Progress">In Progress</option>
                        <option value="Resolved">Resolved</option>
                        <option value="Closed">Closed</option>
                    </select>
                </div>
                
                <div class="col-md-3">
                    <label class="form-label">Category</label>
                    <select class="form-select" id="filter_category">
                        <option value="">All Categories</option>
                        <option value="DATA">Data Issues</option>
                        <option value="SYSTEM">System Issues</option>
                        <option value="ENHANCEMENT">Enhancements</option>
                        <option value="PROCESS">Process Issues</option>
                    </select>
                </div>
                
                <div class="col-md-3">
                    <label class="form-label">Priority</label>
                    <select class="form-select" id="filter_priority">
                        <option value="">All Priorities</option>
                        <option value="Critical">Critical</option>
                        <option value="High">High</option>
                        <option value="Medium">Medium</option>
                        <option value="Low">Low</option>
                    </select>
                </div>
                
                <div class="col-md-3">
                    <label class="form-label">Assigned To</label>
                    <select class="form-select" id="filter_assigned_group">
                        <option value="">All Teams</option>
                        <option value="Data Stewards">Data Stewards</option>
                        <option value="Development Team">Development Team</option>
                        <option value="Process Owners">Process Owners</option>
                        <option value="IT Support">IT Support</option>
                    </select>
                </div>
            </div>
            
            <div class="mt-3">
                <button class="btn btn-primary" onclick="applyFilters()">
                    <i class="bi bi-funnel"></i> Apply Filters
                </button>
                <button class="btn btn-outline-secondary" onclick="resetFilters()">
                    <i class="bi bi-x-circle"></i> Reset
                </button>
            </div>
        </div>
    </div>
    
    <!-- DataTable -->
    <div class="card">
        <div class="card-header">
            <h5 class="card-title mb-0">Issue Log</h5>
        </div>
        <div class="card-body">
            <table id="issues-table" class="table table-hover table-striped">
                <thead>
                    <tr>
                        <th>Issue #</th>
                        <th>Title</th>
                        <th>Category</th>
                        <th>Priority</th>
                        <th>Status</th>
                        <th>Assigned To</th>
                        <th>Requestor</th>
                        <th>Created</th>
                        <th>SLA</th>
                        <th>Actions</th>
                    </tr>
                </thead>
            </table>
        </div>
    </div>
</div>
```

---

## 🎨 UI/UX Guidelines

### Color Scheme

**Priority Colors:**
- Critical: `#dc3545` (Red)
- High: `#ffc107` (Yellow/Amber)
- Medium: `#0dcaf0` (Cyan)
- Low: `#6c757d` (Gray)

**Status Colors:**
- Submitted: `#6c757d` (Gray)
- Assigned: `#0dcaf0` (Cyan)
- In Progress: `#0d6efd` (Blue)
- Resolved: `#198754` (Green)
- Closed: `#20c997` (Teal)
- Cancelled: `#6c757d` (Gray)

### Icons (Bootstrap Icons)

- Data: `bi-database`
- System: `bi-bug`
- Enhancement: `bi-lightbulb`
- Process: `bi-diagram-3`
- Training: `bi-book`
- Access: `bi-key`

---

## 📱 Responsive Behavior

- Mobile: Single column, stacked cards
- Tablet: 2 columns in step 1
- Desktop: 3 columns in step 1

---

## ⚡ JavaScript Functionality

### Form Validation
```javascript
function validateStep(stepNumber) {
    const step = $('#step-' + stepNumber);
    const requiredFields = step.find('[required]');
    let isValid = true;
    
    requiredFields.each(function() {
        if (!$(this).val()) {
            $(this).addClass('is-invalid');
            isValid = false;
        } else {
            $(this).removeClass('is-invalid');
        }
    });
    
    return isValid;
}
```

### Auto-save Draft
```javascript
// Save form data to localStorage every 30 seconds
setInterval(function() {
    const formData = $('#issue-form').serialize();
    localStorage.setItem('issue_draft', formData);
}, 30000);

// Restore draft on page load
$(document).ready(function() {
    if (localStorage.getItem('issue_draft')) {
        // Show restore prompt
    }
});
```

---

## 🔔 Notifications

### Success Message
```javascript
Swal.fire({
    icon: 'success',
    title: 'Issue Submitted!',
    html: `Your issue has been submitted successfully.<br>
           Issue Number: <strong>${issueNumber}</strong><br>
           Assigned to: <strong>${assignedGroup}</strong><br>
           Expected response within <strong>${slaHours} hours</strong>`,
    confirmButtonText: 'View Issue'
});
```

---

**End of Form Specification**
