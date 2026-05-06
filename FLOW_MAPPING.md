# Power Automate Flow → Backend Service Mapping

## Overview
This document maps all 55 Power Automate flows to equivalent backend services in the new application.

---

## 1. Activity Management Flows (6 flows → 3 services)

### Service: `ActivityTransitionService`

| Power Automate Flow | Backend Method | Trigger | Implementation |
|---------------------|----------------|---------|----------------|
| **CopyActivitiestoWorkTransitionsTable** | `copy_to_work_transitions()` | When activity.in_transition_scope = True | Background task monitors changes, creates work_transitions record |
| **CopyActivitiestocentralRepositoryTransitioned** | `copy_back_to_central_repository()` | When all transition phases = "Completed" | Background task checks completion, updates status |
| **CopyActivitiestoMECTable** | `copy_to_mec()` | When activity.in_mec = True AND MEC enabled | Background task creates month_end_checklist record |
| **DeleteActivitiestoWorkTransitionsTable** | `delete_from_transitions()` | After successful copy back | Auto-delete after archiving |
| **DeleteActivitiesFromMEC** | `delete_from_mec()` | When MEC disabled OR period ends | Background cleanup task |
| **DeleteActivitiestocentralRepositoryInProgress** | `archive_activity()` | Admin action | Soft delete (is_active = 0) |

**Tech Implementation:**
- **Scheduler**: APScheduler (runs every 5 minutes)
- **Queue**: Redis for async processing
- **Pattern**: Observer pattern for data changes

---

## 2. MEC (Month End Checklist) Flows (2 flows → 1 service)

### Service: `MECService`

| Power Automate Flow | Backend Method | Implementation |
|---------------------|----------------|----------------|
| **TurnOnMECFunctions** | `enable_mec(period)` | - Update mec_status table<br>- Bulk insert eligible activities into month_end_checklist<br>- Send notifications to assigned users |
| **TurnOffMECFunctions** | `disable_mec()` | - Update mec_status table<br>- Archive completed items<br>- Clear pending items |

**API Endpoints:**
```
POST /api/mec/enable
POST /api/mec/disable
GET  /api/mec/status
GET  /api/mec/checklist?period={period}
```

---

## 3. Central Repository Update Request Flows (10 flows → 1 service with handlers)

### Service: `CentralRepositoryRequestService`

| Power Automate Flow | Backend Method | Request Type | Handler |
|---------------------|----------------|--------------|---------|
| **CRRURLocation** | `process_request(type='Location')` | Location | `LocationUpdateHandler` |
| **CRRURTime** | `process_request(type='Time')` | Time | `TimeUpdateHandler` |
| **CRRURProcessandSubprocess** | `process_request(type='ProcessSubprocess')` | Process/Subprocess | `ProcessUpdateHandler` |
| **CRRURControls** | `process_request(type='Controls')` | Controls | `ControlsUpdateHandler` |
| **CRRUROwnership** | `process_request(type='Ownership')` | Ownership | `OwnershipUpdateHandler` |
| **CRRURSOP** | `process_request(type='SOP')` | SOP | `SOPUpdateHandler` |
| **CRRURNorthStar** | `process_request(type='NorthStar')` | North Star | `NorthStarUpdateHandler` |
| **CRRURFinancialStatementCategory** | `process_request(type='FSCategory')` | Financial Statement | `FSCategoryUpdateHandler` |
| **CRRURMonthEnd** | `process_request(type='MonthEnd')` | Month End | `MonthEndUpdateHandler` |
| **CRRURNewActivitiesUpload** | `bulk_upload_activities()` | New Activities | `BulkUploadHandler` |

**API Endpoints:**
```
POST   /api/requests/central-repository
GET    /api/requests/central-repository?status={status}
PUT    /api/requests/central-repository/{id}/approve
PUT    /api/requests/central-repository/{id}/reject
POST   /api/activities/bulk-upload
```

**Implementation Pattern:**
- **Strategy Pattern** for different request types
- **Command Pattern** for approval workflow
- **Email Notifications** for status updates

---

## 4. Work Transition Update Request Flows (6 flows → 1 service)

### Service: `WorkTransitionRequestService`

| Power Automate Flow | Backend Method | Request Type |
|---------------------|----------------|--------------|
| **WTRURProcessandSubProcess** | `process_request(type='ProcessSubprocess')` | Process/SubProcess |
| **WTRURTime** | `process_request(type='Time')` | Time |
| **WTRUROwnership** | `process_request(type='Ownership')` | Ownership |
| **WTRURSOP** | `process_request(type='SOP')` | SOP |
| **WTRURProjects** | `process_request(type='Projects')` | Projects |
| **WTRURTransitionPhases** | `process_request(type='TransitionPhases')` | Transition Phases |

**API Endpoints:**
```
POST   /api/requests/work-transitions
GET    /api/requests/work-transitions
PUT    /api/requests/work-transitions/{id}/approve
PUT    /api/requests/work-transitions/{id}/reject
```

---

## 5. Employee Management Flows (5 flows → 1 service)

### Service: `EmployeeService`

| Power Automate Flow | Backend Method | HTTP Method | Endpoint |
|---------------------|----------------|-------------|----------|
| **AOAddNewUser** | `create_employee()` | POST | `/api/employees` |
| **AOEditUser** | `update_employee()` | PUT | `/api/employees/{id}` |
| **AOMassEditEmployees** | `bulk_update_employees()` | PUT | `/api/employees/bulk` |
| **AOMassUpdateEmployees** / **AOMassUploadEmployees** | `bulk_import_employees()` | POST | `/api/employees/import` |
| **UserRURNewUser** / **UserRURUserInformation** / **UserRURUserProfile** | `process_employee_request()` | POST | `/api/requests/employees` |

**Features:**
- Excel file parsing (openpyxl)
- Data validation (email format, unique constraints)
- Azure AD integration for user lookup
- Audit logging

---

## 6. Site Management Flows (5 flows → 1 service)

### Service: `SiteService`

| Power Automate Flow | Backend Method |
|---------------------|----------------|
| **AOAddSite** | `create_site()` |
| **AOEditSite** | `update_site()` |
| **AOMassEditSites** | `bulk_update_sites()` |
| **AOMassUploadSites** | `bulk_import_sites()` |
| **SitesRUR*** (4 flows) | `process_site_request()` |

**API Endpoints:**
```
POST   /api/sites
GET    /api/sites
PUT    /api/sites/{id}
DELETE /api/sites/{id}
POST   /api/sites/import
POST   /api/requests/sites
```

---

## 7. Project Management Flows (5 flows → 1 service)

### Service: `ProjectService`

| Power Automate Flow | Backend Method |
|---------------------|----------------|
| **AOAddProject** | `create_project()` |
| **AOEditProject** | `update_project()` |
| **AOMassEditProject** | `bulk_update_projects()` |
| **AOMassUploadProjects** | `bulk_import_projects()` |
| **ProjectRUR*** (3 flows) | `process_project_request()` |

---

## 8. Control Management Flows (5 flows → 1 service)

### Service: `ControlService`

| Power Automate Flow | Backend Method |
|---------------------|----------------|
| **AOAddControl** | `create_control()` |
| **AOEditControl** | `update_control()` |
| **AOMassEditControls** | `bulk_update_controls()` |
| **AOMassUploadMultipleControls** | `bulk_import_controls()` |
| **ControlRUR*** (3 flows) | `process_control_request()` |

---

## 9. General Support Flow (1 flow → 1 service)

### Service: `SupportService`

| Power Automate Flow | Backend Method | Implementation |
|---------------------|----------------|----------------|
| **AOGeneralSupportRequest** | `create_support_ticket()` | - Create record in general_requests table<br>- Send email notification<br>- Assign to support team |

**API Endpoints:**
```
POST   /api/support/tickets
GET    /api/support/tickets
PUT    /api/support/tickets/{id}
```

---

## Backend Service Architecture

### Core Services Layer
```python
services/
├── __init__.py
├── activity_service.py           # Activity CRUD + search
├── activity_transition_service.py # Replace 6 copy/delete flows
├── mec_service.py                 # Replace 2 MEC flows
├── request_service.py             # Base class for all RUR flows
│   ├── cr_request_service.py     # 10 CR RUR flows
│   ├── wt_request_service.py     # 6 WT RUR flows
│   └── entity_request_service.py # 12 Entity RUR flows
├── employee_service.py            # Replace 5 employee flows
├── site_service.py                # Replace 5 site flows
├── project_service.py             # Replace 5 project flows
├── control_service.py             # Replace 5 control flows
├── support_service.py             # Replace 1 support flow
├── notification_service.py        # Email notifications
├── import_service.py              # Excel/CSV bulk imports
└── audit_service.py               # Audit logging
```

### Background Jobs (replaces automated flows)
```python
jobs/
├── __init__.py
├── transition_monitor.py          # Monitors activity changes
├── mec_scheduler.py               # MEC period management
├── notification_queue.py          # Async email sending
└── data_sync.py                   # Periodic data validation
```

### Utilities
```python
utils/
├── __init__.py
├── email_sender.py                # SMTP/SendGrid integration
├── excel_parser.py                # openpyxl, pandas
├── validators.py                  # Data validation
└── permissions.py                 # Role-based access control
```

---

## Key Technical Improvements

### 1. Performance Optimizations
| Power Automate Limitation | New Implementation |
|---------------------------|-------------------|
| Sequential processing | Async/await with concurrent processing |
| 1-minute polling interval | Real-time change detection with database triggers |
| No query optimization | Indexed queries, connection pooling |
| Limited batch size | Unlimited batch processing with pagination |

### 2. Reliability Improvements
- **Retry Logic**: Exponential backoff for failed operations
- **Transaction Management**: ACID compliance for multi-step operations
- **Error Handling**: Comprehensive logging and error recovery
- **Data Validation**: Schema validation before processing

### 3. Monitoring & Observability
- **Logging**: Structured logging (JSON format)
- **Metrics**: Prometheus metrics for performance tracking
- **Alerts**: Email/Slack alerts for failures
- **Health Checks**: `/health` endpoint for monitoring

---

## API Response Standards

### Success Response
```json
{
  "success": true,
  "data": { ... },
  "message": "Operation completed successfully",
  "timestamp": "2026-02-19T10:30:00Z"
}
```

### Error Response
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid email format",
    "field": "employee_email"
  },
  "timestamp": "2026-02-19T10:30:00Z"
}
```

### Pagination Response
```json
{
  "success": true,
  "data": [ ... ],
  "pagination": {
    "page": 1,
    "page_size": 50,
    "total_records": 76543,
    "total_pages": 1531
  }
}
```

---

## Next Steps
1. Review and approve database schema
2. Implement backend services
3. Create frontend UI
4. Data migration from SharePoint
5. Testing and deployment
