# Controllership Central - User Guide

## Table of Contents

1. [Getting Started](#getting-started)
2. [Dashboard](#dashboard)
3. [Activities Management](#activities-management)
4. [Work Transitions](#work-transitions)
5. [Issue Log](#issue-log)
6. [Month End Checklist](#month-end-checklist)
7. [Update Requests](#update-requests)
8. [Reports](#reports)
9. [FAQ](#faq)

---

## Getting Started

### Logging In

1. Navigate to the application URL
2. Enter your **Eaton email address**
3. Enter your **password** (check your email for initial password)
4. Click **Sign In**

**First Time Login:**
- You will receive an email with your temporary password
- Change your password immediately after first login
- Click your name in the top right → Change Password

### Navigating the Application

The application has a **sidebar menu** on the left with the following sections:

- 🏠 **Dashboard** - Overview and statistics
- 📋 **Activities** - Central repository of all activities
- 🔄 **Work Transitions** - Knowledge transfer tracking
- ⚠️ **Issue Log** - Report and track issues
- ✅ **Month End Checklist** - MEC items and status
- 📝 **Update Requests** - Submit and approve changes
- 📊 **Reports** - Analytics and exports

---

## Dashboard

The dashboard provides a quick overview of the system:

### KPI Cards

1. **Total Activities** - Total number of activities in the system
2. **Active Transitions** - Work transitions currently in progress
3. **Open Issues** - Issues that need attention
4. **MEC Items** - Month-end checklist items for current period

### Recent Activity Tables

- **Recent Activities** - Last 5 activities added/updated
- **Recent Issues** - Last 5 issues reported

### Quick Actions

- Click any KPI card to view filtered list
- Click activity ID to view full details
- Use navigation menu to access specific modules

---

## Activities Management

### Viewing Activities

1. Click **Activities** in sidebar
2. Browse the activities table with the following columns:
   - Activity ID (Data Gathering ID)
   - Activity Details (Level 4)
   - Site
   - Segment
   - Current Owner
   - Frequency
   - In Transition (Yes/No)
   - In MEC (Yes/No)

### Filtering Activities

Use the filter section at the top:

1. **Search** - Search across all activity fields
2. **Site** - Filter by specific site
3. **Segment** - Filter by segment (Electrical, Aerospace, etc.)
4. **Status** - Filter by transition scope status

Click **Apply Filters** to search, or **Reset** to clear filters

### Viewing Activity Details

1. Click the **👁 View** button next to any activity
2. View complete activity information:
   - Activity hierarchy (Level 1-4)
   - Site and segment details
   - Current owner information
   - Frequency and timing
   - Controls and compliance
   - SOP documentation links
   - Transition and MEC status

### Exporting Data

Click **Export to Excel** button to download activities list as Excel file

---

## Work Transitions

Work transitions track knowledge transfer from current owner (trainer) to future owner (trainee).

### Transition Phases

Every work transition has **4 phases**:

1. **SOP Hand-off** 
   - Trainer shares Standard Operating Procedures
   - Trainee reviews documentation
   
2. **Guided Phase**
   - Trainer demonstrates the activity
   - Trainee observes and asks questions
   
3. **Unguided Phase**
   - Trainee performs activity independently
   - Trainer provides feedback
   
4. **Cross Training**
   - Final validation
   - Trainer confirms trainee readiness

### Viewing Transitions

1. Click **Work Transitions** in sidebar
2. View transitions table with:
   - Activity details
   - Trainer (current owner)
   - Trainee (future owner)
   - Status of all 4 phases

### Filtering Transitions

- **Search** - Search by activity or owner names
- **Trainer** - Filter by specific trainer
- **Trainee** - Filter by specific trainee

### Updating Transition Status

1. Click **👁 View** on a transition
2. View detailed transition information
3. See phase status with color coding:
   - 🟢 Green - Completed/Approved
   - 🔵 Blue - In Progress
   - 🔴 Red - Issue/Blocked
   - ⚪ Gray - Not Started

---

## Issue Log

Track and resolve issues related to activities, transitions, or general work.

### Severity Levels

- 🔴 **High** - Urgent, impacts critical operations
- 🟡 **Medium** - Important but not urgent
- 🟢 **Low** - Minor issues, nice-to-have fixes

### Issue Status

- **Submitted** - New issue, awaiting assignment
- **In Progress** - Being worked on
- **Completed** - Resolved and closed

### Submitting an Issue

1. Click **Issue Log** in sidebar
2. Click **+ Create Issue** button
3. Fill in the form:
   - Issue Type (Process, System, Documentation, etc.)
   - Description (detailed explanation)
   - Severity (High/Medium/Low)
   - Related Activity (if applicable)
   - Resolution Owner (who should resolve it)
4. Click **Submit**

### Tracking Issues

1. View issues list with filters:
   - Status (Submitted/In Progress/Completed)
   - Severity (High/Medium/Low)
   - Issue Type
2. Click **👁 View** to see issue details
3. See resolution notes when completed

---

## Month End Checklist

MEC tracks critical activities that must be completed during month-end close.

### MEC Toggle

System administrators can **enable/disable** MEC globally:
- When **enabled**, MEC items appear for all users
- When **disabled**, system operates in normal mode

### Viewing MEC Items

1. Click **Month End Checklist** in sidebar
2. Select the **period** (e.g., Jan 2026)
3. View checklist items with:
   - Activity details
   - Assigned user
   - Due date
   - Completion status
   - Site/segment

### Completing MEC Items

1. Find your assigned MEC item
2. Complete the activity according to SOP
3. Mark as **Completed** with timestamp
4. Add notes if needed

### MEC Reporting

- Filter by site, status, or assigned user
- Export to Excel for management reporting
- Track completion percentage

---

## Update Requests

Submit requests to update activity details, employee information, or master data.

### Request Types

1. **Activity Updates** - Change activity ownership, location, timing, etc.
2. **Work Transition Updates** - Modify transition timeline or owners
3. **Employee Updates** - Update employee details
4. **Site Updates** - Change site information
5. **Project/Control Updates** - Master data changes

### Submitting Update Request

1. Click **Update Requests** in sidebar
2. Click **+ New Request** button
3. Select request type
4. Fill in:
   - Current value
   - Requested new value
   - Justification (required)
   - Priority
5. Click **Submit**

### Request Approval Process

- **Pending** - Awaiting admin review
- **Under Review** - Admin is evaluating
- **Approved** - Changes will be applied
- **Rejected** - Request denied (with reason)

### For Administrators Only

Admins can approve/reject requests:

1. Click on pending request
2. Review requested changes
3. Read justification
4. Click **Approve** or **Reject**
5. Add review notes
6. Approved changes auto-apply to database

---

## Reports

### Available Reports

1. **Activities by Site** - Activity distribution across sites
2. **Transition Progress** - Work transition status summary
3. **Issue Analytics** - Issue trends and resolution times
4. **MEC Compliance** - Month-end checklist completion rates
5. **Update Request Trends** - Request volume and approval rates

### Generating Reports

1. Click **Reports** in sidebar
2. Select report type
3. Choose date range
4. Apply filters (site, segment, owner, etc.)
5. Click **Generate Report**
6. View on-screen or export to Excel/PDF

### Scheduling Reports

Contact your system administrator to set up:
- Automatic weekly/monthly reports
- Email delivery to stakeholders
- Custom dashboards

---

## FAQ

### How do I change my password?

1. Click your name in top-right corner
2. Select "Change Password"
3. Enter current password
4. Enter new password (twice)
5. Click "Change Password"

### I forgot my password. What do I do?

Contact your team lead or system administrator to reset your password.

### How do I update activity information?

Submit an **Update Request** with the changes you need. Admin will review and approve if appropriate.

### Can I export data to Excel?

Yes! Most pages have an **Export to Excel** button. You can also generate custom reports with Excel export.

### How often is data updated?

- Activities, transitions, issues are **real-time**
- Background sync runs **every 5-10 minutes**
- Statistics refresh **daily**

### Who can approve update requests?

Only **System Administrators** can approve/reject update requests. Regular users can submit requests.

### How do I know if an activity is in transition?

Look for the **In Transition** column in activities list:
- 🔵 **Yes** badge means activity is currently in transition
- Gray **No** badge means no active transition

### What is the difference between "In Transition Scope" and active transition?

- **In Transition Scope** - Activity is planned for future transition
- **Active Transition** - Transition is currently happening with trainer/trainee assigned

### How do I find activities without an owner?

1. Go to Activities page
2. Use advanced filters
3. Filter by "Owner = None" or "Owner = Unassigned"
4. These activities need ownership assignment

### Can I access the application on mobile?

Yes! The application is **responsive** and works on tablets and phones. For best experience, use:
- Desktop/laptop for data entry and complex tasks
- Tablet for viewing and simple updates
- Phone for quick lookups

### Who do I contact for technical support?

Contact the GFSS Controllership Central support team:
- Email: controllership-support@eaton.com
- Teams: GFSS Controllership Central channel
- Submit an **Issue** in the Issue Log (Type: System)

### Can I see audit history of changes?

Yes, administrators can view full audit logs showing:
- What changed
- Who made the change
- When it happened
- Old vs. new values

---

## Additional Help

For more detailed help or questions not covered in this guide:

1. **Submit an Issue** - Use the Issue Log (Type: Question/Help)
2. **Email Support** - controllership-support@eaton.com
3. **Training Sessions** - Watch for announcements about training webinars
4. **Documentation** - Check SharePoint for additional guides and videos

---

**Document Version**: 1.0  
**Last Updated**: February 2026  
**Maintained By**: GFSS Controllership Central Team
