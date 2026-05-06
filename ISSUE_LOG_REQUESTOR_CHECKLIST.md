# Issue Log - Requestor Information Collection Checklist
**Controllership Central Application**

---

## 📋 Quick Reference: What Information to Collect

This document provides a simplified checklist of information to collect from requestors when they submit an issue.

---

## ✅ ALWAYS REQUIRED (All Issue Types)

### Basic Information
- [ ] **Issue Title** (max 300 characters)
- [ ] **Issue Description** (detailed explanation)
- [ ] **Issue Category** (dropdown selection - determines routing)
- [ ] **Priority** (Critical / High / Medium / Low)
- [ ] **Severity** (Blocker / Major / Minor / Trivial)
- [ ] **Requestor Name** (auto-filled from login)
- [ ] **Requestor Email** (auto-filled from login)

---

## 🔀 CONDITIONAL FIELDS (Based on Issue Type)

### 1️⃣ FOR DATA ISSUES → Routes to **Data Stewards**

**Issue Categories:**
- DATA_MISSING
- DATA_INCORRECT
- DATA_DUPLICATE
- DATA_SYNC_ERROR
- DATA_VALIDATION_ERROR
- DATA_IMPORT_ERROR
- DATA_EXPORT_ERROR

**Additional Information to Collect:**
- [ ] Which field/column has the problem?
- [ ] What is the expected value?
- [ ] What is the actual (incorrect) value?
- [ ] Do you know the correct data?
- [ ] How many records are affected?
  - Single record
  - Few (2-5)
  - Several (6-20)
  - Many (21-50)
  - Mass update needed (50+)
- [ ] Related Activity ID (if applicable)
- [ ] Related Site (if applicable)

**Example Scenario:**
> **Title:** "Incorrect owner shown for Activity 17442"  
> **Description:** "The current owner for activity 17442 shows 'John Smith' but should be 'Jane Doe' based on the transition completed last month."  
> **Category:** DATA_INCORRECT  
> **Expected:** Jane Doe (jane.doe@eaton.com)  
> **Actual:** John Smith (john.smith@eaton.com)  
> **Affected Records:** Single record

---

### 2️⃣ FOR SYSTEM/TECHNICAL ISSUES → Routes to **Development Team**

**Issue Categories:**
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

**Additional Information to Collect:**
- [ ] **Steps to Reproduce** (numbered list - REQUIRED)
  ```
  1. Go to Activities page
  2. Click on 'View' for activity 17442
  3. Error appears
  ```
- [ ] **Expected Behavior** (what should happen)
- [ ] **Actual Behavior** (what actually happens)
- [ ] **Error Message** (exact text if any)
- [ ] **Error Code** (if displayed)
- [ ] **When did it happen?** (date/time)
- [ ] **How often?**
  - Always (every time)
  - Intermittent (sometimes)
  - One-time (only once)
- [ ] **Browser** (auto-captured: Chrome, Edge, Firefox, etc.)
- [ ] **Screenshot** (upload if possible)
- [ ] **How many users affected?**

**Example Scenario:**
> **Title:** "404 error when viewing activity details"  
> **Description:** "When I try to view details for certain activities, I get a 404 page not found error."  
> **Category:** SYSTEM_BUG  
> **Steps to Reproduce:**
> 1. Login to application
> 2. Navigate to Activities page
> 3. Click 'View' button for Activity ID 17442
> 4. 404 error page appears  
> **Expected:** Activity details page should load  
> **Actual:** 404 error page displayed  
> **Frequency:** Always - happens for multiple activities  
> **Screenshot:** Attached

---

### 3️⃣ FOR ENHANCEMENT REQUESTS → Routes to **Development Team**

**Issue Categories:**
- FEATURE_REQUEST
- ENHANCEMENT
- UI_IMPROVEMENT
- FUNCTIONALITY_ADDITION

**Additional Information to Collect:**
- [ ] **Feature Description** (what do you want - REQUIRED)
- [ ] **Business Justification** (why is it needed - REQUIRED)
- [ ] **Expected Benefits**
  - Time savings (hours per week/month)
  - Error reduction
  - User experience improvement
- [ ] **Current Workaround** (how do you do it now?)
- [ ] **How many users would benefit?**
- [ ] **Financial Impact** (if quantifiable)

**Example Scenario:**
> **Title:** "Add bulk delete functionality for activities"  
> **Description:** "Currently, we can only delete activities one at a time, which is very time-consuming when cleaning up duplicates."  
> **Category:** ENHANCEMENT  
> **Business Justification:** "When we need to remove duplicate or obsolete activities, doing it one-by-one takes approximately 10 hours per month across the team."  
> **Expected Benefits:** Save 8-10 hours per month, reduce manual effort  
> **Current Workaround:** Manual deletion one by one  
> **Users Benefiting:** All data stewards (approx. 15 users)

---

### 4️⃣ FOR PROCESS ISSUES → Routes to **Process Owners**

**Issue Categories:**
- PROCESS_ISSUE
- SOP_CLARIFICATION
- SOP_MISSING
- SOP_OUTDATED
- ACTIVITY_REASSIGNMENT
- ACTIVITY_NO_LONGER_NEEDED
- WORKFLOW_ISSUE

**Additional Information to Collect:**
- [ ] **Current Process** (how it works now)
- [ ] **What needs to change?** (clarification/update needed)
- [ ] **SOP Reference** (document number/name if applicable)
- [ ] **Why is this a problem?** (impact explanation)
- [ ] **Related Activity** (if activity-specific)
- [ ] **Related Project** (if project-specific)
- [ ] **New Owner** (if reassignment needed)

**Example Scenario:**
> **Title:** "Activity 17442 should be reassigned to GFSS team"  
> **Description:** "This activity was part of the PAFA COE transition and should now be owned by the GFSS team instead of the current site owner."  
> **Category:** ACTIVITY_REASSIGNMENT  
> **Current Process:** Activity owned by Site 7210  
> **Desired Change:** Should be owned by GFSS team member  
> **Impact:** Incorrect ownership causing confusion in month-end process  
> **Activity ID:** 17442

---

### 5️⃣ FOR ACCESS ISSUES → Routes to **IT Support**

**Issue Categories:**
- SYSTEM_ACCESS
- PERMISSION_ISSUE
- AUTHENTICATION_ERROR

**Additional Information to Collect:**
- [ ] **What can't you access?** (specific module/feature)
- [ ] **Error message** (if any)
- [ ] **Your role in the system**
- [ ] **Should you have access?** (manager approval)
- [ ] **Related to specific Activity/Site?**

**Example Scenario:**
> **Title:** "Cannot access Work Transition module"  
> **Description:** "When I click on Work Transitions in the menu, I get 'Access Denied' error."  
> **Category:** SYSTEM_ACCESS  
> **Error Message:** "Access Denied: You do not have permission to view this resource"  
> **Current Role:** Trainee  
> **Should Have Access:** Yes - I have 12 active transitions assigned to me  
> **Manager Approval:** Approved by Jane Smith (manager)

---

### 6️⃣ FOR TRAINING/DOCUMENTATION → Routes to **Training Team**

**Issue Categories:**
- TRAINING_NEEDED
- DOCUMENTATION_ISSUE
- DOCUMENTATION_MISSING

**Additional Information to Collect:**
- [ ] **What do you need help with?**
- [ ] **Have you checked existing documentation?**
- [ ] **Which SOP or guide?** (if documentation issue)
- [ ] **What is unclear?** (specific section/step)
- [ ] **Your role** (Trainee, Trainer, Process Owner)

**Example Scenario:**
> **Title:** "Need training on Month End Checklist module"  
> **Description:** "I'm a new trainee and need guidance on using the MEC module."  
> **Category:** TRAINING_NEEDED  
> **Documentation Checked:** Yes, reviewed user guide but need hands-on training  
> **Role:** Trainee  
> **Team:** RTR Team

---

## 🎯 OPTIONAL BUT RECOMMENDED (All Types)

### Context Information
- [ ] **Related Activity** (Activity ID / Data Gathering ID)
- [ ] **Related Site** (Site code/name)
- [ ] **Related Project** (Project name)
- [ ] **Related Work Transition** (if transition-related)
- [ ] **Related Control** (if SOX control-related)

### Impact Assessment  
- [ ] **Business Impact Level**
  - Low - Minimal impact
  - Medium - Moderate impact  
  - High - Significant financial/operational impact
  - Critical - SOX/Compliance/Regulatory concern
- [ ] **SOX Related?** (Yes/No checkbox)
- [ ] **Estimated Hours Lost** (per week/month)
- [ ] **Number of Users Affected**
- [ ] **Financial Impact** (if quantifiable)

### Additional Details
- [ ] **Attachments**
  - Screenshots
  - Excel files
  - Documents
  - Error logs
- [ ] **Workaround Available?** (Yes/No)
  - If yes, describe workaround
- [ ] **Is this recurring?** (happened before?)
  - If yes, reference previous issue numbers
- [ ] **Urgency Reason** (why does this need fast resolution?)

---

## 🔄 AUTO-ROUTING SUMMARY TABLE

| Issue Category | Routes To | SLA Response | SLA Resolution |
|----------------|-----------|--------------|----------------|
| DATA_* (all data issues) | **Data Stewards** | 4-8 hours | 24-72 hours |
| SYSTEM_* (bugs, errors) | **Development Team** | 2-8 hours | 4-72 hours |
| PERFORMANCE_* | **Development Team** | 4-8 hours | 24-72 hours |
| FEATURE_REQUEST | **Development Team** | 24 hours | 20 days |
| ENHANCEMENT | **Development Team** | 24 hours | 20 days |
| PROCESS_* | **Process Owners** | 8 hours | 2-3 days |
| ACTIVITY_* | **Process Owners** | 8 hours | 2 days |
| SOP_* | **Process Owners** | 8 hours | 2-3 days |
| SYSTEM_ACCESS | **IT Support** | 4 hours | 24 hours |
| PERMISSION_ISSUE | **IT Support** | 4 hours | 24 hours |
| AUTHENTICATION_* | **IT Support** | 2 hours | 8 hours |
| TRAINING_* | **Training Team** | 24 hours | 5 days |
| DOCUMENTATION_* | **Training Team** | 24 hours | 3 days |
| RESOURCE_* | **Resource Management** | 24 hours | 5 days |

---

## 📝 SAMPLE ISSUE SUBMISSION WORKFLOW

### User Journey:

1. **User clicks "Report Issue"**

2. **Step 1: Select Issue Type**
   - Shows 6 cards: Data, System, Enhancement, Process, Training, Access
   - User selects: "System/Technical Issue"

3. **Step 2: Basic Information**
   - Title: "Cannot export activities to Excel"
   - Category dropdown shows only SYSTEM_* categories
   - User selects: "EXPORT_ERROR"
   - System shows: "Will be routed to: Development Team"
   - Description: User provides details
   - Priority: High
   - Severity: Major

4. **Step 3: System Issue Details** (Dynamic based on Step 2)
   - Steps to Reproduce: 
     1. Go to Activities page
     2. Select 50 activities
     3. Click "Export to Excel"
     4. Error message appears
   - Expected: Excel file downloads
   - Actual: Error "Failed to generate export"
   - Error Message: "Export failed: Timeout error"
   - Frequency: Always
   - Browser: Chrome 121 (auto-detected)
   - Screenshot: uploaded

5. **Step 4: Review & Submit**
   - Shows summary
   - User clicks "Submit"
   - System creates issue: ISS-2026-00125
   - Auto-assigns to "Development Team"
   - Sets SLA: Response within 8 hours, Resolution within 48 hours
   - Sends email to Development Team
   - Sends confirmation to User

---

## 🎬 AFTER SUBMISSION

### What Happens Next:

1. **Issue is Auto-Assigned**
   - Routed to appropriate team based on category
   - SLA clock starts
   - Team receives notification

2. **Issue is Acknowledged**
   - Team member acknowledges within SLA
   - Requestor receives update

3. **Issue is Investigated**
   - Team works on resolution
   - Can add internal notes
   - Can request more information from requestor

4. **Issue is Resolved**
   - Resolution provided
   - Requestor receives notification
   - Requestor verifies fix

5. **Issue is Closed**
   - Requestor confirms resolution
   - Requestor can rate resolution (1-5 stars)
   - Issue marked as Closed

---

## 📊 METRICS TRACKED

For each issue, the system tracks:

- ⏱️ Time to acknowledge (response time)
- ⏱️ Time to resolve (resolution time)
- ✅ SLA met (Yes/No)
- 📈 Escalation (if needed)
- ⭐ Resolution rating (user feedback)
- 🔁 Recurrence (if issue repeats)

---

## 🎯 KEY TAKEAWAYS FOR REQUESTORS

### To Get Fastest Resolution:

1. ✅ **Choose the correct category** - Ensures proper routing
2. ✅ **Provide detailed description** - Reduces back-and-forth
3. ✅ **Include screenshots/examples** - Helps team understand quickly
4. ✅ **Set appropriate priority** - Critical for urgent issues only
5. ✅ **Include steps to reproduce** - Essential for technical issues
6. ✅ **Quantify impact** - Helps prioritize resolution

### Common Mistakes to Avoid:

1. ❌ Vague titles like "Something is broken"
2. ❌ Missing steps to reproduce for system issues
3. ❌ Not including error messages
4. ❌ Setting everything as "Critical" priority
5. ❌ Submitting duplicate issues instead of referencing existing ones

---

**End of Requestor Checklist**
