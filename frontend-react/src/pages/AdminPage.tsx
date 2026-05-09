import { useEffect, useState, useCallback } from 'react'
import { api } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import {
  Users, Building2, FolderOpen, Shield, Clock,
  Database, Settings, Upload, Headphones, ClipboardList,
  Search, Plus, Save, Trash2, Edit, RefreshCw,
  Loader2, Inbox, ChevronDown, ToggleRight, ArrowLeftRight,
  PlusCircle, FileSpreadsheet, Send, Info, CheckCircle, XCircle,
  ListChecks, Copy, FileText,
} from 'lucide-react'
import { toast } from 'sonner'

/* ══════════════════════════════════════════════════════════════
   TAB CONFIG
══════════════════════════════════════════════════════════════ */

type MainTab = 'entities' | 'rur' | 'activity-ops' | 'bulk' | 'general' | 'audit'
type EntityTab = 'employees' | 'sites' | 'projects' | 'controls'

const MAIN_TABS: { key: MainTab; label: string; icon: React.FC<any> }[] = [
  { key: 'entities', label: 'Entity Management', icon: Database },
  { key: 'rur', label: 'Update Requests', icon: FileText },
  { key: 'activity-ops', label: 'Activity Operations', icon: Settings },
  { key: 'bulk', label: 'Bulk Upload', icon: Upload },
  { key: 'general', label: 'General Requests', icon: Headphones },
  { key: 'audit', label: 'Audit Log', icon: ClipboardList },
]

const ENTITY_TABS: { key: EntityTab; label: string; icon: React.FC<any>; color: string }[] = [
  { key: 'employees', label: 'Employees', icon: Users, color: '#10b981' },
  { key: 'sites', label: 'Sites', icon: Building2, color: '#06b6d4' },
  { key: 'projects', label: 'Projects', icon: FolderOpen, color: '#f59e0b' },
  { key: 'controls', label: 'Controls', icon: Shield, color: '#ef4444' },
]

/* ── RUR Configuration (mirrors original admin.html) ── */
type RURType = { value: string; label: string; columns: string[]; choiceFields: Record<string, string[]> }
type RUREntity = { label: string; categories: Record<string, RURType[]> }

const RUR_CONFIG: Record<string, RUREntity> = {
  'central-repository': {
    label: 'Central Repository (Activities)',
    categories: {
      'Location': [
        { value: 'Activity Location', label: 'Activity Location', columns: ['ID', 'Activity Location'], choiceFields: {} },
        { value: 'Region', label: 'Region', columns: ['ID', 'Region'], choiceFields: { 'Region': ['Asia Pac', 'North America', 'Europe', 'South America'] } },
        { value: 'Segment', label: 'Segment', columns: ['ID', 'Segment'], choiceFields: {} },
        { value: 'Site ID', label: 'Site ID', columns: ['ID', 'Site ID'], choiceFields: {} },
      ],
      'Ownership': [
        { value: 'CRM', label: 'CRM Assignment', columns: ['ID', 'CRM ID', 'CRM Name'], choiceFields: {} },
        { value: 'Current Owner', label: 'Current Owner', columns: ['ID', 'Employee ID', 'Activity Current Owner'], choiceFields: {} },
        { value: 'Responsible', label: 'Responsible', columns: ['ID', 'Responsible ID', 'Responsible Name'], choiceFields: {} },
        { value: 'Current Team', label: 'Current Team', columns: ['ID', 'Activity Current Team Owner'], choiceFields: {} },
      ],
      'Process & Subprocess': [
        { value: 'Process and Subprocess', label: 'Process & Subprocess', columns: ['ID', 'Process (Level 2)', 'Sub Process (Level 3)'], choiceFields: {} },
        { value: 'Process', label: 'Process (Level 2)', columns: ['ID', 'Process (Level 2)'], choiceFields: {} },
        { value: 'Subprocess', label: 'Subprocess (Level 3)', columns: ['ID', 'Sub Process (Level 3)'], choiceFields: {} },
      ],
      'Time': [
        { value: 'WorkDay KPI', label: 'Work Day KPI', columns: ['ID', 'Work Day KPI'], choiceFields: {} },
      ],
      'Month End Checklist': [
        { value: 'In Month End Check List', label: 'In Month End Check List', columns: ['ID', 'In Month End Check List Scope'], choiceFields: { 'In Month End Check List Scope': ['Yes', 'No'] } },
        { value: 'Sequential Number', label: 'Sequential Number (S.No.)', columns: ['ID', 'S.No.'], choiceFields: {} },
      ],
      'Financial Statement Category': [
        { value: 'Update Fin Category', label: 'Fin Statement Category', columns: ['ID', 'Fin Statement Category'], choiceFields: {} },
      ],
      'Controls': [
        { value: 'Control', label: 'Control ID', columns: ['ID', 'Control ID'], choiceFields: {} },
      ],
      'North Star Ownership': [
        { value: 'North Star', label: 'North Star', columns: ['ID', 'North Star'], choiceFields: { 'North Star': ['Yes', 'No'] } },
      ],
      'SOP': [
        { value: 'SOP Exist', label: 'SOP Exist', columns: ['ID', 'SOP'], choiceFields: { 'SOP': ['Yes', 'No', 'Not Required'] } },
        { value: 'SOP Link', label: 'SOP Link', columns: ['ID', 'SOP Link'], choiceFields: {} },
      ],
      'Status': [
        { value: 'In Work Transition', label: 'In Work Transition', columns: ['ID', 'In Transition Scope'], choiceFields: { 'In Transition Scope': ['Yes', 'No'] } },
      ],
      'New Records': [
        { value: 'New Activities', label: 'New Activities Upload', columns: ['Site ID', 'Activity Type', 'Sub Activity', 'Description', 'Frequency', 'Owner', 'Owner Email', 'Region'], choiceFields: {} },
      ],
    },
  },
  'work-transition': {
    label: 'Work Transitions',
    categories: {
      'Location': [
        { value: 'Update Activity Location', label: 'Activity Location', columns: ['ID', 'Activity Location'], choiceFields: {} },
      ],
      'Process & Subprocess': [
        { value: 'Process Assignment', label: 'Process Assignment', columns: ['ID', 'Process (Level 2)', 'Sub Process (Level 3)'], choiceFields: {} },
        { value: 'Process', label: 'Process (Level 2)', columns: ['ID', 'Process (Level 2)'], choiceFields: {} },
        { value: 'Subprocess', label: 'Subprocess (Level 3)', columns: ['ID', 'Sub Process (Level 3)'], choiceFields: {} },
      ],
      'Project': [
        { value: 'Project', label: 'Project Assignment', columns: ['ID', 'Project ID'], choiceFields: {} },
      ],
      'SOP': [
        { value: 'SOP Status', label: 'SOP Status', columns: ['ID', 'SOP Status'], choiceFields: { 'SOP Status': ['Approved', 'Rejected', 'Under Review', 'Pending', 'N/A'] } },
        { value: 'SOP Link', label: 'SOP Link', columns: ['ID', 'SOP Link'], choiceFields: {} },
      ],
      'Ownership': [
        { value: 'Future Owner', label: 'Future Owner', columns: ['ID', 'Future Owner ID', 'Future Owner Name'], choiceFields: {} },
        { value: 'Activity Future Team', label: 'Future Team', columns: ['ID', 'Future Team'], choiceFields: {} },
        { value: 'SOP Approver', label: 'SOP Approver', columns: ['ID', 'SOP Approver ID', 'SOP Approver Name'], choiceFields: {} },
        { value: 'Current Owner', label: 'Current Owner', columns: ['ID', 'Current Owner ID', 'Current Owner Name'], choiceFields: {} },
        { value: 'Current Team', label: 'Current Team', columns: ['ID', 'Current Team'], choiceFields: {} },
      ],
      'Transition Phases': [
        { value: 'Cross Training Phase', label: 'Cross Training Phase', columns: ['ID', 'Cross Training Status'], choiceFields: { 'Cross Training Status': ['Not Started', 'In Progress', 'Completed', 'Blocked'] } },
        { value: 'Guided Phase', label: 'Guided Phase', columns: ['ID', 'Guided Status'], choiceFields: { 'Guided Status': ['Not Started', 'In Progress', 'Completed', 'Blocked'] } },
        { value: 'Unguided Phase', label: 'Unguided Phase', columns: ['ID', 'Unguided Status'], choiceFields: { 'Unguided Status': ['Not Started', 'In Progress', 'Completed', 'Blocked'] } },
      ],
      'Time': [
        { value: 'Sprint', label: 'Sprint', columns: ['ID', 'Sprint'], choiceFields: {} },
      ],
    },
  },
  'employee': {
    label: 'Employees',
    categories: {
      'User Information': [
        { value: 'Employee Number', label: 'Employee Number', columns: ['ID', 'Employee Number'], choiceFields: {} },
        { value: 'Employee Name', label: 'Employee Name', columns: ['ID', 'Employee Name'], choiceFields: {} },
        { value: 'Employee Email', label: 'Employee Email', columns: ['ID', 'Employee Email'], choiceFields: {} },
      ],
      'User Profile': [
        { value: 'Type of User', label: 'Type of User', columns: ['ID', 'User Type'], choiceFields: { 'User Type': ['Admin', 'User', 'Manager', 'Viewer'] } },
        { value: 'Employee Location', label: 'Employee Location', columns: ['ID', 'Location'], choiceFields: {} },
        { value: 'Employee Status', label: 'Employee Status', columns: ['ID', 'Is Active'], choiceFields: { 'Is Active': ['true', 'false'] } },
      ],
      'New User': [
        { value: 'Add Employee', label: 'Add New Employee', columns: ['Employee Number', 'Employee Name', 'Employee Email', 'User Type', 'Location', 'Manager Email'], choiceFields: {} },
      ],
    },
  },
  'site': {
    label: 'Sites',
    categories: {
      'Site Information': [
        { value: 'Entity ID', label: 'Entity ID', columns: ['ID', 'Site Code'], choiceFields: {} },
        { value: 'Site Number', label: 'Site Number', columns: ['ID', 'Site'], choiceFields: {} },
        { value: 'Site Name', label: 'Site Name', columns: ['ID', 'Site Name'], choiceFields: {} },
      ],
      'Site Location': [
        { value: 'Sector', label: 'Sector', columns: ['ID', 'Sector'], choiceFields: {} },
        { value: 'Segment', label: 'Segment', columns: ['ID', 'Segment'], choiceFields: {} },
        { value: 'Division', label: 'Division', columns: ['ID', 'Division'], choiceFields: {} },
        { value: 'Region', label: 'Region', columns: ['ID', 'Region'], choiceFields: { 'Region': ['Asia Pac', 'North America', 'Europe', 'South America'] } },
        { value: 'Zone', label: 'Zone', columns: ['ID', 'Zone'], choiceFields: {} },
        { value: 'Country', label: 'Country', columns: ['ID', 'Country'], choiceFields: {} },
      ],
      'Ownership': [
        { value: 'Controller', label: 'Controller', columns: ['ID', 'Controller ID', 'Controller Name'], choiceFields: {} },
      ],
      'New Site': [
        { value: 'New Site', label: 'New Site', columns: ['Site Code', 'Site Name', 'Site', 'Region', 'Segment', 'Sector', 'Division', 'Zone', 'Country'], choiceFields: {} },
      ],
    },
  },
  'project': {
    label: 'Projects',
    categories: {
      'Project Information': [
        { value: 'Project Name', label: 'Project Name', columns: ['ID', 'Project Name'], choiceFields: {} },
        { value: 'Project Location', label: 'Project Location', columns: ['ID', 'Project Location'], choiceFields: {} },
      ],
      'Ownership': [
        { value: 'Assign TM', label: 'Assign Transition Manager', columns: ['ID', 'Transition Manager', 'Transition Manager ID'], choiceFields: {} },
        { value: 'Assign PM', label: 'Assign Project Manager', columns: ['ID', 'Project Manager Email', 'Project Manager ID'], choiceFields: {} },
      ],
      'New Project': [
        { value: 'Add Project', label: 'Add New Project', columns: ['Project Code', 'Project Name', 'Project Description', 'Project Type', 'Project Manager Email', 'Transition Manager', 'Project Location'], choiceFields: {} },
      ],
    },
  },
  'control': {
    label: 'Controls',
    categories: {
      'Control Information': [
        { value: 'Name', label: 'Control Name', columns: ['ID', 'Control Name'], choiceFields: {} },
        { value: 'Process', label: 'Control Process', columns: ['ID', 'Process'], choiceFields: {} },
        { value: 'Description', label: 'Control Description', columns: ['ID', 'Control Description'], choiceFields: {} },
      ],
      'Control Profile': [
        { value: 'Frequency', label: 'Frequency', columns: ['ID', 'Frequency'], choiceFields: { 'Frequency': ['Daily', 'Weekly', 'Monthly', 'Quarterly', 'Annually'] } },
        { value: 'North Star', label: 'North Star', columns: ['ID', 'North Star Ownership'], choiceFields: { 'North Star Ownership': ['Yes', 'No'] } },
        { value: 'ARCs Related', label: 'ARCs Related', columns: ['ID', 'ARCs Related'], choiceFields: { 'ARCs Related': ['Yes', 'No'] } },
      ],
      'New Control': [
        { value: 'Add Control', label: 'Add New Control', columns: ['Control Number', 'Control Name', 'Control Description', 'Process', 'Control Type', 'Frequency'], choiceFields: {} },
      ],
    },
  },
}

/* ── COLUMN_ALIASES for flexible CSV header matching ── */
const COLUMN_ALIASES: Record<string, string[]> = {
  id: ['id', 'ID', 'Id'],
  linenumber: ['line_number', 'Line Number', 'LineNumber', 'Title'],
  region: ['region', 'Region', 'REGION'],
  segment: ['segment', 'Segment', 'SEGMENT'],
  siteid: ['site_id', 'Site ID', 'SiteID', 'site_code', 'Site Code', 'EntityID', 'Entity ID'],
  sitename: ['site_name', 'Site Name', 'SiteName', 'Site'],
  activitylocation: ['activity_location', 'Activity Location', 'ActivityLocation', 'Location'],
  processlevel2: ['activity_type', 'Process', 'Process (Level 2)', 'Process Level 2'],
  subprocess: ['sub_activity', 'Sub Process', 'Sub Process (Level 3)', 'SubProcess', 'Subprocess'],
  currentowner: ['first_owner', 'Current Owner', 'CurrentOwner', 'Activity Current Owner', 'Owner'],
  owneremail: ['first_owner_email', 'Owner Email', 'Current Owner Email'],
  employeeid: ['employee_id', 'Employee ID', 'EmployeeID', 'Emp ID'],
  sop: ['sop_exist', 'SOP', 'SOP Exist', 'Has SOP'],
  soplink: ['sop_link', 'SOP Link', 'SOPLink'],
  northstar: ['north_star', 'North Star', 'NorthStar', 'NS'],
  ismonthend: ['is_month_end', 'In Month End Check List Scope', 'MEC', 'Month End'],
  employeenumber: ['employee_number', 'Employee Number', 'EmployeeNumber', 'Emp No'],
  employeename: ['employee_name', 'Employee Name', 'EmployeeName', 'Name'],
  employeeemail: ['employee_email', 'Employee Email', 'EmployeeEmail', 'Email'],
  usertype: ['user_type', 'User Type', 'UserType', 'Type of User'],
  crosstrainingstatus: ['cross_training_status', 'Cross Training Status', 'CrossTrainingStatus', 'Cross Training'],
  guidedstatus: ['guided_status', 'Guided Status', 'GuidedStatus', 'Guided'],
  unguidedstatus: ['unguided_status', 'Unguided Status', 'UnguidedStatus', 'Unguided'],
  sopstatus: ['sop_status', 'SOP Status', 'SOPStatus'],
  frequency: ['frequency', 'Frequency', 'FREQUENCY'],
}

function normalizeColumnName(col: string) {
  return col.toLowerCase().replace(/[\s_\-.]/g, '')
}

function headerMatchesColumn(csvHeader: string, requiredCol: string): boolean {
  const nh = normalizeColumnName(csvHeader)
  const nr = normalizeColumnName(requiredCol)
  if (nh === nr) return true
  for (const aliases of Object.values(COLUMN_ALIASES)) {
    const hm = aliases.some(a => normalizeColumnName(a) === nh)
    const rm = aliases.some(a => normalizeColumnName(a) === nr)
    if (hm && rm) return true
  }
  return false
}

function parseCSVRow(row: string): string[] {
  const result: string[] = []
  let current = ''
  let inQuotes = false
  for (let i = 0; i < row.length; i++) {
    const c = row[i]
    if (c === '"') { inQuotes = !inQuotes }
    else if (c === ',' && !inQuotes) { result.push(current.trim().replace(/^"|"$/g, '')); current = '' }
    else { current += c }
  }
  result.push(current.trim().replace(/^"|"$/g, ''))
  return result
}

type CSVValidation = {
  valid: boolean
  rowCount: number
  validRows: number
  headers: string[]
  errors: string[]
  matchedColumns: string[]
}

function validateRURCSV(csvText: string, columns: string[], choiceFields: Record<string, string[]>): CSVValidation {
  const lines = csvText.split(/\r?\n/).filter(l => l.trim())
  if (lines.length < 2) return { valid: false, rowCount: 0, validRows: 0, headers: [], errors: ['File must have at least a header row and one data row'], matchedColumns: [] }

  const headers = parseCSVRow(lines[0])
  const missing = columns.filter(rc => !headers.some(h => headerMatchesColumn(h, rc)))
  if (missing.length > 0) return { valid: false, rowCount: lines.length - 1, validRows: 0, headers, errors: [`Missing required columns: ${missing.join(', ')}`], matchedColumns: columns.filter(rc => headers.some(h => headerMatchesColumn(h, rc))) }

  // Build column index map
  const colIndex: Record<string, number> = {}
  for (const rc of columns) {
    const idx = headers.findIndex(h => headerMatchesColumn(h, rc))
    if (idx >= 0) colIndex[rc.toLowerCase()] = idx
  }

  const errors: string[] = []
  let validRows = 0
  const hasId = columns.some(c => c.toLowerCase() === 'id')
  const idIdx = colIndex['id']

  for (let i = 1; i < lines.length; i++) {
    const row = parseCSVRow(lines[i])
    const rowErrors: string[] = []

    // ID required for update-type requests
    if (hasId && idIdx !== undefined && (!row[idIdx] || !row[idIdx].trim())) {
      rowErrors.push(`Row ${i}: ID column is required and cannot be empty`)
    }

    // Choice field validation
    for (const [field, allowed] of Object.entries(choiceFields)) {
      const ci = colIndex[field.toLowerCase()]
      if (ci !== undefined && row[ci]) {
        const val = row[ci].trim()
        if (val && !allowed.some(av => av.toLowerCase() === val.toLowerCase())) {
          rowErrors.push(`Row ${i}: "${field}" must be one of: ${allowed.join(', ')} (got: "${val}")`)
        }
      }
    }

    if (rowErrors.length === 0) validRows++
    errors.push(...rowErrors)
  }

  return { valid: errors.length === 0, rowCount: lines.length - 1, validRows, headers, errors: errors.slice(0, 10), matchedColumns: columns.filter(rc => headers.some(h => headerMatchesColumn(h, rc))) }
}

/* ── Shared styles ── */
const cardStyle: React.CSSProperties = { background: '#fff', border: '1px solid #e2e8f0', borderRadius: 10, overflow: 'hidden' }
const cardHeaderStyle: React.CSSProperties = { padding: '14px 20px', borderBottom: '1px solid #f1f5f9', background: '#f8fafc', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }
const cardTitleStyle: React.CSSProperties = { fontSize: '0.875rem', fontWeight: 600, color: '#0f172a', margin: 0, display: 'flex', alignItems: 'center', gap: 8 }
const formGridStyle: React.CSSProperties = { display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 14 }
const formGrid3Style: React.CSSProperties = { display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 14 }
const formGroupStyle: React.CSSProperties = { display: 'flex', flexDirection: 'column', gap: 5 }
const formLabelStyle: React.CSSProperties = { fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.03em' }
const formInputStyle: React.CSSProperties = { height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.813rem', color: '#0f172a', background: '#fff', outline: 'none', width: '100%' }
const formSelectStyle: React.CSSProperties = { ...formInputStyle }
const formTextareaStyle: React.CSSProperties = { ...formInputStyle, height: 'auto', minHeight: 72, padding: '8px 12px' }
const formActionsStyle: React.CSSProperties = { display: 'flex', gap: 8, marginTop: 18, justifyContent: 'flex-end', paddingTop: 14, borderTop: '1px solid #f1f5f9' }
const badgeSuccessStyle: React.CSSProperties = { display: 'inline-flex', alignItems: 'center', padding: '2px 8px', borderRadius: 9999, fontSize: '0.688rem', fontWeight: 500, background: '#ecfdf5', color: '#047857', border: '1px solid #a7f3d0' }
const badgeSecondaryStyle: React.CSSProperties = { display: 'inline-flex', alignItems: 'center', padding: '2px 8px', borderRadius: 9999, fontSize: '0.688rem', fontWeight: 500, background: '#f1f5f9', color: '#64748b', border: '1px solid #e2e8f0' }
const badgeDangerStyle: React.CSSProperties = { display: 'inline-flex', alignItems: 'center', padding: '2px 8px', borderRadius: 9999, fontSize: '0.688rem', fontWeight: 500, background: '#fef2f2', color: '#b91c1c', border: '1px solid #fecaca' }
const badgeWarningStyle: React.CSSProperties = { display: 'inline-flex', alignItems: 'center', padding: '2px 8px', borderRadius: 9999, fontSize: '0.688rem', fontWeight: 500, background: '#fffbeb', color: '#92400e', border: '1px solid #fcd34d' }
const badgeInfoStyle: React.CSSProperties = { display: 'inline-flex', alignItems: 'center', padding: '2px 8px', borderRadius: 9999, fontSize: '0.688rem', fontWeight: 500, background: '#eff6ff', color: '#1e40af', border: '1px solid #bfdbfe' }
const thStyle: React.CSSProperties = { background: '#f8fafc', color: '#475569', fontWeight: 600, fontSize: '0.7rem', textTransform: 'uppercase', letterSpacing: '0.04em', padding: '10px 12px', borderBottom: '1px solid #e2e8f0', textAlign: 'left', whiteSpace: 'nowrap' }
const tdStyle: React.CSSProperties = { padding: '9px 12px', fontSize: '0.813rem', color: '#334155', borderBottom: '1px solid #f1f5f9' }

function ResultBox({ type, message, details }: { type: 'success' | 'error' | 'info'; message: string; details?: string }) {
  const styles: Record<string, React.CSSProperties> = {
    success: { padding: '12px 14px', borderRadius: 6, marginTop: 10, fontSize: '0.813rem', background: '#ecfdf5', border: '1px solid #a7f3d0', color: '#047857' },
    error: { padding: '12px 14px', borderRadius: 6, marginTop: 10, fontSize: '0.813rem', background: '#fef2f2', border: '1px solid #fecaca', color: '#b91c1c' },
    info: { padding: '12px 14px', borderRadius: 6, marginTop: 10, fontSize: '0.813rem', background: '#eff6ff', border: '1px solid #bfdbfe', color: '#1e40af' },
  }
  return (
    <div style={styles[type]}>
      <strong>{type === 'success' ? 'Success' : type === 'error' ? 'Error' : 'Info'}:</strong> {message}
      {details && <><br /><small>{details}</small></>}
    </div>
  )
}

/* ══════════════════════════════════════════════════════════════
   MAIN COMPONENT
══════════════════════════════════════════════════════════════ */

export default function AdminPage() {
  // Tab state
  const [mainTab, setMainTab] = useState<MainTab>('entities')
  const [entityTab, setEntityTab] = useState<EntityTab>('employees')

  // KPI
  const [kpi, setKpi] = useState<any>({ employees: 0, sites: 0, projects: 0, controls: 0, pending_requests: 0 })

  // Entity data
  const [empData, setEmpData] = useState<any[]>([])
  const [siteData, setSiteData] = useState<any[]>([])
  const [projData, setProjData] = useState<any[]>([])
  const [ctrlData, setCtrlData] = useState<any[]>([])
  const [empTotal, setEmpTotal] = useState(0)
  const [siteTotal, setSiteTotal] = useState(0)
  const [projTotal, setProjTotal] = useState(0)
  const [ctrlTotal, setCtrlTotal] = useState(0)
  const [entityLoading, setEntityLoading] = useState(false)
  const [empSearch, setEmpSearch] = useState('')
  const [siteSearch, setSiteSearch] = useState('')
  const [projSearch, setProjSearch] = useState('')
  const [ctrlSearch, setCtrlSearch] = useState('')

  // Entity form state
  const [empForm, setEmpForm] = useState<any>({})
  const [empEditId, setEmpEditId] = useState<number | null>(null)
  const [empResult, setEmpResult] = useState<{ type: string; message: string; details?: string } | null>(null)
  const [empSubmitting, setEmpSubmitting] = useState(false)

  const [siteForm, setSiteForm] = useState<any>({})
  const [siteEditId, setSiteEditId] = useState<number | null>(null)
  const [siteResult, setSiteResult] = useState<any>(null)
  const [siteSubmitting, setSiteSubmitting] = useState(false)

  const [projForm, setProjForm] = useState<any>({})
  const [projEditId, setProjEditId] = useState<number | null>(null)
  const [projResult, setProjResult] = useState<any>(null)
  const [projSubmitting, setProjSubmitting] = useState(false)

  const [ctrlForm, setCtrlForm] = useState<any>({})
  const [ctrlEditId, setCtrlEditId] = useState<number | null>(null)
  const [ctrlResult, setCtrlResult] = useState<any>(null)
  const [ctrlSubmitting, setCtrlSubmitting] = useState(false)

  // RUR state
  const [rurEntity, setRurEntity] = useState('')
  const [rurType, setRurType] = useState('')
  const [rurReason, setRurReason] = useState('')
  const [rurFile, setRurFile] = useState<File | null>(null)
  const [rurResult, setRurResult] = useState<any>(null)
  const [rurSubmitting, setRurSubmitting] = useState(false)
  const [rurValidation, setRurValidation] = useState<CSVValidation | null>(null)
  const [rurDragOver, setRurDragOver] = useState(false)

  // Activity Ops state
  const [mecActivityId, setMecActivityId] = useState('')
  const [mecResult, setMecResult] = useState<any>(null)
  const [bulkMecIds, setBulkMecIds] = useState('')
  const [bulkMecAction, setBulkMecAction] = useState('true')
  const [bulkMecResult, setBulkMecResult] = useState<any>(null)
  const [copyWtId, setCopyWtId] = useState('')
  const [copyWtResult, setCopyWtResult] = useState<any>(null)
  const [newActForm, setNewActForm] = useState<any>({})
  const [newActResult, setNewActResult] = useState<any>(null)

  // Bulk Upload state
  const [bulkEntity, setBulkEntity] = useState('')
  const [bulkOperation, setBulkOperation] = useState('create')
  const [bulkFile, setBulkFile] = useState<File | null>(null)
  const [bulkResult, setBulkResult] = useState<any>(null)
  const [bulkSubmitting, setBulkSubmitting] = useState(false)

  // General Requests state
  const [genForm, setGenForm] = useState<any>({})
  const [genResult, setGenResult] = useState<any>(null)
  const [genData, setGenData] = useState<any[]>([])
  const [genSubmitting, setGenSubmitting] = useState(false)

  // Audit state
  const [auditTable, setAuditTable] = useState('')
  const [auditAction, setAuditAction] = useState('')
  const [auditData, setAuditData] = useState<any[]>([])
  const [auditLoading, setAuditLoading] = useState(false)

  /* ── Loaders ── */
  const loadKPI = useCallback(async () => {
    try {
      const res = await api.getAdminSummary()
      setKpi(res.data || res || {})
    } catch { /* silent */ }
  }, [])

  const loadEmployees = useCallback(async () => {
    setEntityLoading(true)
    try {
      const res = await api.getEmployees({ page: 1, page_size: 500, ...(empSearch && { search: empSearch }) })
      setEmpData(res.data?.items || res.items || [])
      setEmpTotal(res.data?.total || res.total || 0)
    } catch { toast.error('Failed to load employees') }
    finally { setEntityLoading(false) }
  }, [empSearch])

  const loadSites = useCallback(async () => {
    setEntityLoading(true)
    try {
      const res = await api.getSites({ page: 1, page_size: 500, ...(siteSearch && { search: siteSearch }) })
      setSiteData(res.data?.items || res.items || [])
      setSiteTotal(res.data?.total || res.total || 0)
    } catch { toast.error('Failed to load sites') }
    finally { setEntityLoading(false) }
  }, [siteSearch])

  const loadProjects = useCallback(async () => {
    setEntityLoading(true)
    try {
      const res = await api.getProjects({ page: 1, page_size: 500, ...(projSearch && { search: projSearch }) })
      setProjData(res.data?.items || res.items || [])
      setProjTotal(res.data?.total || res.total || 0)
    } catch { toast.error('Failed to load projects') }
    finally { setEntityLoading(false) }
  }, [projSearch])

  const loadControls = useCallback(async () => {
    setEntityLoading(true)
    try {
      const res = await api.getControls({ page: 1, page_size: 500, ...(ctrlSearch && { search: ctrlSearch }) })
      setCtrlData(res.data?.items || res.items || [])
      setCtrlTotal(res.data?.total || res.total || 0)
    } catch { toast.error('Failed to load controls') }
    finally { setEntityLoading(false) }
  }, [ctrlSearch])

  const loadGeneralRequests = useCallback(async () => {
    try {
      const res = await api.adminGetGeneralRequests({ page: 1, limit: 50 })
      setGenData(res.data?.items || res.items || [])
    } catch { /* silent */ }
  }, [])

  const loadAuditLog = useCallback(async () => {
    setAuditLoading(true)
    try {
      const params: Record<string, unknown> = { page: 1, limit: 100 }
      if (auditTable) params.table_name = auditTable
      if (auditAction) params.action = auditAction
      const res = await api.adminGetAuditLog(params)
      setAuditData(res.data?.items || res.items || [])
    } catch { toast.error('Failed to load audit log') }
    finally { setAuditLoading(false) }
  }, [auditTable, auditAction])

  // Debounced search effects to prevent excessive API calls
  useEffect(() => {
    const timer = setTimeout(() => {
      if (mainTab === 'entities' && entityTab === 'employees') loadEmployees()
    }, 300)
    return () => clearTimeout(timer)
  }, [empSearch, mainTab, entityTab, loadEmployees])

  useEffect(() => {
    const timer = setTimeout(() => {
      if (mainTab === 'entities' && entityTab === 'sites') loadSites()
    }, 300)
    return () => clearTimeout(timer)
  }, [siteSearch, mainTab, entityTab, loadSites])

  useEffect(() => {
    const timer = setTimeout(() => {
      if (mainTab === 'entities' && entityTab === 'projects') loadProjects()
    }, 300)
    return () => clearTimeout(timer)
  }, [projSearch, mainTab, entityTab, loadProjects])

  useEffect(() => {
    const timer = setTimeout(() => {
      if (mainTab === 'entities' && entityTab === 'controls') loadControls()
    }, 300)
    return () => clearTimeout(timer)
  }, [ctrlSearch, mainTab, entityTab, loadControls])

  useEffect(() => { loadKPI() }, [loadKPI])

  // Main tab loads (entities are handled by debounced effects above)
  useEffect(() => {
    if (mainTab === 'general') loadGeneralRequests()
    else if (mainTab === 'audit') loadAuditLog()
  }, [mainTab, loadGeneralRequests, loadAuditLog])

  /* ── Entity CRUD Handlers ── */
  const handleEntitySubmit = async (entity: EntityTab) => {
    const formMap: Record<EntityTab, any> = { employees: empForm, sites: siteForm, projects: projForm, controls: ctrlForm }
    const editIdMap: Record<EntityTab, number | null> = { employees: empEditId, sites: siteEditId, projects: projEditId, controls: ctrlEditId }
    const setSubmitting: Record<EntityTab, (v: boolean) => void> = { employees: setEmpSubmitting, sites: setSiteSubmitting, projects: setProjSubmitting, controls: setCtrlSubmitting }
    const setResult: Record<EntityTab, (v: any) => void> = { employees: setEmpResult, sites: setSiteResult, projects: setProjResult, controls: setCtrlResult }
    const resetForm: Record<EntityTab, () => void> = {
      employees: () => { setEmpForm({}); setEmpEditId(null) },
      sites: () => { setSiteForm({}); setSiteEditId(null) },
      projects: () => { setProjForm({}); setProjEditId(null) },
      controls: () => { setCtrlForm({}); setCtrlEditId(null) },
    }
    const loaders: Record<EntityTab, () => void> = { employees: loadEmployees, sites: loadSites, projects: loadProjects, controls: loadControls }

    const form = formMap[entity]
    const editId = editIdMap[entity]
    setSubmitting[entity](true)
    setResult[entity](null)
    try {
      const params: Record<string, string> = {}
      Object.keys(form).forEach(k => { if (form[k] !== undefined && form[k] !== '') params[k] = String(form[k]) })

      if (editId) {
        if (entity === 'employees') await api.adminUpdateEmployee(editId, params)
        else if (entity === 'sites') await api.adminUpdateSite(editId, params)
        else if (entity === 'projects') await api.adminUpdateProject(editId, params)
        else await api.adminUpdateControl(editId, params)
        setResult[entity]({ type: 'success', message: `${entity.slice(0, -1)} updated successfully` })
      } else {
        if (entity === 'employees') await api.adminCreateEmployee(params)
        else if (entity === 'sites') await api.adminCreateSite(params)
        else if (entity === 'projects') await api.adminCreateProject(params)
        else await api.adminCreateControl(params)
        setResult[entity]({ type: 'success', message: `${entity.slice(0, -1)} created successfully` })
      }
      resetForm[entity]()
      loaders[entity]()
      loadKPI()
    } catch (err: any) {
      setResult[entity]({ type: 'error', message: err.message || 'Operation failed' })
    } finally { setSubmitting[entity](false) }
  }

  const handleEntityDelete = async (entity: EntityTab, id: number, name: string) => {
    if (!confirm(`Are you sure you want to deactivate ${name}?`)) return
    try {
      if (entity === 'employees') await api.adminDeleteEmployee(id)
      else if (entity === 'sites') await api.adminDeleteSite(id)
      else if (entity === 'projects') await api.adminDeleteProject(id)
      else await api.adminDeleteControl(id)
      toast.success(`${entity.slice(0, -1)} deactivated`)
      if (entity === 'employees') loadEmployees()
      else if (entity === 'sites') loadSites()
      else if (entity === 'projects') loadProjects()
      else loadControls()
      loadKPI()
    } catch (err: any) { toast.error(err.message || 'Delete failed') }
  }

  const handleEntityEdit = (entity: EntityTab, row: any) => {
    if (entity === 'employees') {
      setEmpForm({ employee_number: row.employee_number, employee_name: row.employee_name, employee_email: row.employee_email, user_type: row.user_type, location: row.location, manager_email: row.manager_email })
      setEmpEditId(row.id)
    } else if (entity === 'sites') {
      setSiteForm({ site_code: row.site_code, site_name: row.site_name, site: row.site, region: row.region, segment: row.segment, sector: row.sector, division: row.division, zone: row.zone, country: row.country, location: row.location, controller_id: row.controller_id, controller_name: row.controller_name, site_controller_email: row.site_controller_email, tm_email: row.tm_email, pm_email: row.pm_email })
      setSiteEditId(row.id)
    } else if (entity === 'projects') {
      setProjForm({ project_code: row.project_code, project_name: row.project_name, project_description: row.project_description, project_type: row.project_type, project_manager_email: row.project_manager_email, project_manager_id: row.project_manager_id, transition_manager: row.transition_manager, transition_manager_id: row.transition_manager_id, project_location: row.project_location, status: row.status, start_date: row.start_date?.slice(0, 10), target_end_date: row.target_end_date?.slice(0, 10) })
      setProjEditId(row.id)
    } else {
      setCtrlForm({ control_number: row.control_number, control_name: row.control_name, control_description: row.control_description, process: row.process, control_type: row.control_type, control_category: row.control_category, frequency: row.frequency, north_star_ownership: row.north_star_ownership, arcs_related: row.arcs_related, control_owner_email: row.control_owner_email, is_sox_control: row.is_sox_control })
      setCtrlEditId(row.id)
    }
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  /* ── RUR Handler ── */
  // Get current RUR type config
  const rurConfig = rurEntity && rurType ? (() => {
    const entityCfg = RUR_CONFIG[rurEntity]
    if (!entityCfg) return null
    for (const types of Object.values(entityCfg.categories)) {
      const found = types.find(t => t.value === rurType)
      if (found) return found
    }
    return null
  })() : null

  // CSV validation effect: validate when file or rurType changes
  const validateFile = useCallback(async (file: File | null) => {
    if (!file || !rurConfig) { setRurValidation(null); return }
    try {
      const text = await file.text()
      const result = validateRURCSV(text, rurConfig.columns, rurConfig.choiceFields)
      setRurValidation(result)
    } catch { setRurValidation({ valid: false, rowCount: 0, validRows: 0, headers: [], errors: ['Failed to read file'], matchedColumns: [] }) }
  }, [rurConfig])

  useEffect(() => { validateFile(rurFile) }, [rurFile, validateFile])

  const handleRURFileSelect = (file: File | null) => {
    setRurFile(file)
    setRurResult(null)
  }

  const handleRURSubmit = async () => {
    if (!rurEntity || !rurType) { toast.error('Select entity and request type'); return }
    if (!rurFile) { toast.error('Upload a CSV file'); return }
    if (rurValidation && !rurValidation.valid) { toast.error('Fix CSV validation errors before submitting'); return }
    setRurSubmitting(true)
    setRurResult(null)
    try {
      const fd = new FormData()
      fd.append('target_entity', rurEntity)
      fd.append('request_type', rurType)
      fd.append('reason', rurReason || '')
      fd.append('file', rurFile)
      const res = await api.adminCreateRUR(fd)
      setRurResult({ type: 'success', message: res.message || 'Update request created', details: res.data?.request_number ? `Request #: ${res.data.request_number}` : undefined })
      setRurEntity(''); setRurType(''); setRurReason(''); setRurFile(null); setRurValidation(null)
    } catch (err: any) {
      setRurResult({ type: 'error', message: err.message || 'Submission failed' })
    } finally { setRurSubmitting(false) }
  }

  /* ── Activity Ops Handlers ── */
  const handleMecToggle = async () => {
    if (!mecActivityId) { toast.error('Enter activity ID'); return }
    try {
      const res = await api.adminToggleMEC(Number(mecActivityId))
      setMecResult({ type: 'success', message: res.message || 'MEC toggled', details: res.new_value !== undefined ? `New value: ${res.new_value}` : undefined })
      setMecActivityId('')
    } catch (err: any) { setMecResult({ type: 'error', message: err.message }) }
  }

  const handleBulkMec = async () => {
    if (!bulkMecIds.trim()) { toast.error('Enter activity IDs'); return }
    try {
      const res = await api.adminBulkToggleMEC({ activity_ids: bulkMecIds, mec_scope: bulkMecAction })
      setBulkMecResult({ type: 'success', message: res.message || 'Bulk MEC updated' })
      setBulkMecIds('')
    } catch (err: any) { setBulkMecResult({ type: 'error', message: err.message }) }
  }

  const handleCopyToWT = async () => {
    if (!copyWtId) { toast.error('Enter activity ID'); return }
    try {
      const res = await api.adminCopyToWT(Number(copyWtId))
      setCopyWtResult({ type: 'success', message: res.message || 'Copied to Work Transition', details: res.wt_id ? `WT ID: ${res.wt_id}` : undefined })
      setCopyWtId('')
    } catch (err: any) { setCopyWtResult({ type: 'error', message: err.message }) }
  }

  const handleNewActivity = async () => {
    try {
      const params: Record<string, string> = {}
      Object.keys(newActForm).forEach(k => { if (newActForm[k]) params[k] = String(newActForm[k]) })
      const res = await api.adminCreateActivity(params)
      setNewActResult({ type: 'success', message: res.message || 'Activity created', details: res.activity_id ? `ID: ${res.activity_id}` : undefined })
      setNewActForm({})
    } catch (err: any) { setNewActResult({ type: 'error', message: err.message }) }
  }

  /* ── Bulk Upload Handler ── */
  const handleBulkUpload = async () => {
    if (!bulkEntity || !bulkFile) { toast.error('Select entity and file'); return }
    setBulkSubmitting(true)
    setBulkResult(null)
    try {
      const fd = new FormData()
      fd.append('file', bulkFile)
      fd.append('operation', bulkOperation)
      const res = await api.adminBulkUpload(bulkEntity, fd)
      setBulkResult({ type: 'success', message: res.message || `Processed ${res.processed || 0} records`, details: res.errors?.length ? `${res.errors.length} errors` : undefined })
      setBulkFile(null)
    } catch (err: any) {
      setBulkResult({ type: 'error', message: err.message || 'Upload failed' })
    } finally { setBulkSubmitting(false) }
  }

  /* ── General Request Handler ── */
  const handleGenSubmit = async () => {
    if (!genForm.title || !genForm.category) { toast.error('Fill in required fields'); return }
    setGenSubmitting(true)
    setGenResult(null)
    try {
      const params: Record<string, string> = {}
      Object.keys(genForm).forEach(k => { if (genForm[k]) params[k] = String(genForm[k]) })
      const res = await api.adminCreateGeneralRequest(params)
      setGenResult({ type: 'success', message: res.message || 'Request submitted', details: res.request_number ? `#${res.request_number}` : undefined })
      setGenForm({})
      loadGeneralRequests()
    } catch (err: any) {
      setGenResult({ type: 'error', message: err.message || 'Submission failed' })
    } finally { setGenSubmitting(false) }
  }

  /* ══════════════════════════════════════════════════════════════
     RENDER
  ══════════════════════════════════════════════════════════════ */
  const kpiCards = [
    { label: 'Employees', value: kpi.employees ?? 0, icon: Users, color: '#10b981' },
    { label: 'Sites', value: kpi.sites ?? 0, icon: Building2, color: '#06b6d4' },
    { label: 'Projects', value: kpi.projects ?? 0, icon: FolderOpen, color: '#f59e0b' },
    { label: 'Controls', value: kpi.controls ?? 0, icon: Shield, color: '#ef4444' },
    { label: 'Pending Requests', value: kpi.pending_requests ?? 0, icon: Clock, color: '#8b5cf6' },
  ]

  return (
    <div style={{ maxWidth: 1280, margin: '0 auto' }}>
      {/* Page Header */}
      <div style={{ marginBottom: 24 }}>
        <h1 style={{ fontSize: '1.25rem', fontWeight: 700, color: '#0f172a', margin: 0 }}>Admin Operations</h1>
        <p style={{ fontSize: '0.813rem', color: '#64748b', marginTop: 2 }}>System administration, entity management, and bulk operations</p>
      </div>

      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 14, marginBottom: 24 }}>
        {kpiCards.map((c) => (
          <div key={c.label} style={{ ...cardStyle, padding: '16px 18px', display: 'flex', alignItems: 'center', gap: 14 }}>
            <div style={{ width: 40, height: 40, borderRadius: 10, background: `${c.color}14`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <c.icon size={18} color={c.color} />
            </div>
            <div>
              <div style={{ fontSize: '1.25rem', fontWeight: 700, color: '#0f172a' }}>{typeof c.value === 'number' ? c.value.toLocaleString() : c.value}</div>
              <div style={{ fontSize: '0.688rem', color: '#64748b', textTransform: 'uppercase', fontWeight: 500, letterSpacing: '0.03em' }}>{c.label}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Main Tab Navigation */}
      <div style={{ display: 'flex', gap: 2, marginBottom: 20, borderBottom: '2px solid #e2e8f0', paddingBottom: 0 }}>
        {MAIN_TABS.map((t) => {
          const active = mainTab === t.key
          return (
            <button key={t.key} onClick={() => setMainTab(t.key)} style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '10px 18px', fontSize: '0.813rem', fontWeight: active ? 600 : 500, color: active ? '#7c3aed' : '#64748b', background: active ? '#f5f3ff' : 'transparent', border: 'none', borderBottom: active ? '2px solid #7c3aed' : '2px solid transparent', marginBottom: -2, cursor: 'pointer', borderRadius: '6px 6px 0 0', transition: 'all 0.15s' }}>
              <t.icon size={15} />
              {t.label}
            </button>
          )
        })}
      </div>

      {/* ═══ TAB 1: ENTITY MANAGEMENT ═══ */}
      {mainTab === 'entities' && (
        <div>
          {/* Entity Sub-tabs */}
          <div style={{ display: 'flex', gap: 10, marginBottom: 18 }}>
            {ENTITY_TABS.map((et) => {
              const active = entityTab === et.key
              return (
                <button key={et.key} onClick={() => setEntityTab(et.key)} style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '8px 16px', fontSize: '0.75rem', fontWeight: active ? 600 : 500, color: active ? '#fff' : '#475569', background: active ? et.color : '#f1f5f9', border: 'none', borderRadius: 6, cursor: 'pointer', transition: 'all 0.15s' }}>
                  <et.icon size={14} />
                  {et.label}
                </button>
              )
            })}
          </div>

          {/* ── Employees ── */}
          {entityTab === 'employees' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
              <div style={cardStyle}>
                <div style={cardHeaderStyle}>
                  <h3 style={cardTitleStyle}><Plus size={15} color="#10b981" />{empEditId ? 'Edit Employee' : 'Add New Employee'}</h3>
                  {empEditId && <Button size="sm" variant="secondary" onClick={() => { setEmpForm({}); setEmpEditId(null); setEmpResult(null) }} style={{ fontSize: '0.75rem', height: 30 }}>Cancel Edit</Button>}
                </div>
                <div style={{ padding: 20 }}>
                  <div style={formGridStyle}>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Employee Number *</label><input style={formInputStyle} placeholder="e.g. C2700148" value={empForm.employee_number || ''} onChange={(e) => setEmpForm({ ...empForm, employee_number: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Full Name *</label><input style={formInputStyle} placeholder="Full name" value={empForm.employee_name || ''} onChange={(e) => setEmpForm({ ...empForm, employee_name: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Email *</label><input style={formInputStyle} type="email" placeholder="email@eaton.com" value={empForm.employee_email || ''} onChange={(e) => setEmpForm({ ...empForm, employee_email: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>User Type</label><select style={formSelectStyle} value={empForm.user_type || ''} onChange={(e) => setEmpForm({ ...empForm, user_type: e.target.value })}><option value="">Select type</option><option value="User">User</option><option value="Admin">Admin</option><option value="Super Admin">Super Admin</option></select></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Location</label><input style={formInputStyle} placeholder="Location" value={empForm.location || ''} onChange={(e) => setEmpForm({ ...empForm, location: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Manager Email</label><input style={formInputStyle} type="email" placeholder="manager@eaton.com" value={empForm.manager_email || ''} onChange={(e) => setEmpForm({ ...empForm, manager_email: e.target.value })} /></div>
                  </div>
                  <div style={formActionsStyle}>
                    <Button variant="secondary" onClick={() => { setEmpForm({}); setEmpEditId(null); setEmpResult(null) }} style={{ fontSize: '0.75rem', height: 34 }}><RefreshCw size={13} style={{ marginRight: 4 }} />Reset</Button>
                    <Button onClick={() => handleEntitySubmit('employees')} disabled={empSubmitting} style={{ fontSize: '0.75rem', height: 34, background: '#7c3aed', color: '#fff' }}>{empSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Save size={13} style={{ marginRight: 4 }} />}{empEditId ? 'Update Employee' : 'Add Employee'}</Button>
                  </div>
                  {empResult && <ResultBox type={empResult.type} message={empResult.message} details={empResult.details} />}
                </div>
              </div>

              {/* Employee Directory Table */}
              <div style={cardStyle}>
                <div style={cardHeaderStyle}>
                  <h3 style={cardTitleStyle}><ListChecks size={15} color="#10b981" />Employee Directory ({empTotal})</h3>
                  <div style={{ position: 'relative' }}>
                    <Search size={14} style={{ position: 'absolute', left: 10, top: 9, color: '#94a3b8' }} />
                    <input style={{ ...formInputStyle, paddingLeft: 30, width: 220 }} placeholder="Search employees..." value={empSearch} onChange={(e) => setEmpSearch(e.target.value)} />
                  </div>
                </div>
                <div style={{ overflowX: 'auto' }}>
                  {entityLoading ? (
                    <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}><Loader2 size={22} color="#7c3aed" style={{ animation: 'spin 1s linear infinite' }} /></div>
                  ) : (
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                      <thead><tr>{['ID', 'Number', 'Name', 'Email', 'Type', 'Location', 'Active', 'Actions'].map(h => <th key={h} style={thStyle}>{h}</th>)}</tr></thead>
                      <tbody>
                        {empData.length === 0 ? (
                          <tr><td colSpan={8} style={{ ...tdStyle, textAlign: 'center', padding: 40, color: '#94a3b8' }}><Inbox size={24} style={{ margin: '0 auto 8px', display: 'block', opacity: 0.4 }} />No employees found</td></tr>
                        ) : empData.map((r: any) => (
                          <tr key={r.id} style={{ transition: 'background 0.1s' }} onMouseEnter={(e) => (e.currentTarget.style.background = '#fafafa')} onMouseLeave={(e) => (e.currentTarget.style.background = '')}>
                            <td style={{ ...tdStyle, fontFamily: 'monospace', fontSize: '0.75rem', color: '#94a3b8' }}>{r.id}</td>
                            <td style={{ ...tdStyle, fontWeight: 500 }}>{r.employee_number}</td>
                            <td style={tdStyle}>{r.employee_name}</td>
                            <td style={{ ...tdStyle, fontSize: '0.75rem' }}>{r.employee_email}</td>
                            <td style={tdStyle}>{r.employee_type || '-'}</td>
                            <td style={tdStyle}>{r.location || '-'}</td>
                            <td style={tdStyle}><span style={r.is_active !== false ? badgeSuccessStyle : badgeSecondaryStyle}>{r.is_active !== false ? 'Active' : 'Inactive'}</span></td>
                            <td style={tdStyle}>
                              <div style={{ display: 'flex', gap: 4 }}>
                                <button onClick={() => handleEntityEdit('employees', r)} style={{ padding: '4px 8px', border: '1px solid #e2e8f0', borderRadius: 4, background: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 3, fontSize: '0.688rem', color: '#475569' }}><Edit size={12} />Edit</button>
                                <button onClick={() => handleEntityDelete('employees', r.id, r.employee_name)} style={{ padding: '4px 8px', border: '1px solid #fecaca', borderRadius: 4, background: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 3, fontSize: '0.688rem', color: '#dc2626' }}><Trash2 size={12} />Deactivate</button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* ── Sites ── */}
          {entityTab === 'sites' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
              <div style={cardStyle}>
                <div style={cardHeaderStyle}>
                  <h3 style={cardTitleStyle}><Plus size={15} color="#06b6d4" />{siteEditId ? 'Edit Site' : 'Add New Site'}</h3>
                  {siteEditId && <Button size="sm" variant="secondary" onClick={() => { setSiteForm({}); setSiteEditId(null); setSiteResult(null) }} style={{ fontSize: '0.75rem', height: 30 }}>Cancel Edit</Button>}
                </div>
                <div style={{ padding: 20 }}>
                  <div style={formGrid3Style}>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Site Code *</label><input style={formInputStyle} placeholder="e.g. 1247" value={siteForm.site_code || ''} onChange={(e) => setSiteForm({ ...siteForm, site_code: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Site Name *</label><input style={formInputStyle} placeholder="Site name" value={siteForm.site_name || ''} onChange={(e) => setSiteForm({ ...siteForm, site_name: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Site</label><input style={formInputStyle} placeholder="Site" value={siteForm.site || ''} onChange={(e) => setSiteForm({ ...siteForm, site: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Region</label><select style={formSelectStyle} value={siteForm.region || ''} onChange={(e) => setSiteForm({ ...siteForm, region: e.target.value })}><option value="">Select region</option><option value="Asia Pac">Asia Pac</option><option value="North America">North America</option><option value="Europe">Europe</option><option value="South America">South America</option></select></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Segment</label><input style={formInputStyle} placeholder="Segment" value={siteForm.segment || ''} onChange={(e) => setSiteForm({ ...siteForm, segment: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Sector</label><input style={formInputStyle} placeholder="Sector" value={siteForm.sector || ''} onChange={(e) => setSiteForm({ ...siteForm, sector: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Division</label><input style={formInputStyle} placeholder="Division" value={siteForm.division || ''} onChange={(e) => setSiteForm({ ...siteForm, division: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Zone</label><input style={formInputStyle} placeholder="Zone" value={siteForm.zone || ''} onChange={(e) => setSiteForm({ ...siteForm, zone: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Country</label><input style={formInputStyle} placeholder="Country" value={siteForm.country || ''} onChange={(e) => setSiteForm({ ...siteForm, country: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Location</label><input style={formInputStyle} placeholder="Location" value={siteForm.location || ''} onChange={(e) => setSiteForm({ ...siteForm, location: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Controller ID</label><input style={formInputStyle} placeholder="Controller ID" value={siteForm.controller_id || ''} onChange={(e) => setSiteForm({ ...siteForm, controller_id: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Controller Name</label><input style={formInputStyle} placeholder="Controller name" value={siteForm.controller_name || ''} onChange={(e) => setSiteForm({ ...siteForm, controller_name: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Controller Email</label><input style={formInputStyle} type="email" placeholder="controller@eaton.com" value={siteForm.site_controller_email || ''} onChange={(e) => setSiteForm({ ...siteForm, site_controller_email: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>TM Email</label><input style={formInputStyle} type="email" placeholder="tm@eaton.com" value={siteForm.tm_email || ''} onChange={(e) => setSiteForm({ ...siteForm, tm_email: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>PM Email</label><input style={formInputStyle} type="email" placeholder="pm@eaton.com" value={siteForm.pm_email || ''} onChange={(e) => setSiteForm({ ...siteForm, pm_email: e.target.value })} /></div>
                  </div>
                  <div style={formActionsStyle}>
                    <Button variant="secondary" onClick={() => { setSiteForm({}); setSiteEditId(null); setSiteResult(null) }} style={{ fontSize: '0.75rem', height: 34 }}><RefreshCw size={13} style={{ marginRight: 4 }} />Reset</Button>
                    <Button onClick={() => handleEntitySubmit('sites')} disabled={siteSubmitting} style={{ fontSize: '0.75rem', height: 34, background: '#7c3aed', color: '#fff' }}>{siteSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Save size={13} style={{ marginRight: 4 }} />}{siteEditId ? 'Update Site' : 'Add Site'}</Button>
                  </div>
                  {siteResult && <ResultBox type={siteResult.type} message={siteResult.message} details={siteResult.details} />}
                </div>
              </div>

              {/* Sites Table */}
              <div style={cardStyle}>
                <div style={cardHeaderStyle}>
                  <h3 style={cardTitleStyle}><ListChecks size={15} color="#06b6d4" />Site Directory ({siteTotal})</h3>
                  <div style={{ position: 'relative' }}>
                    <Search size={14} style={{ position: 'absolute', left: 10, top: 9, color: '#94a3b8' }} />
                    <input style={{ ...formInputStyle, paddingLeft: 30, width: 220 }} placeholder="Search sites..." value={siteSearch} onChange={(e) => setSiteSearch(e.target.value)} />
                  </div>
                </div>
                <div style={{ overflowX: 'auto' }}>
                  {entityLoading ? (
                    <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}><Loader2 size={22} color="#7c3aed" style={{ animation: 'spin 1s linear infinite' }} /></div>
                  ) : (
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                      <thead><tr>{['ID', 'Code', 'Name', 'Region', 'Segment', 'Location', 'Active', 'Actions'].map(h => <th key={h} style={thStyle}>{h}</th>)}</tr></thead>
                      <tbody>
                        {siteData.length === 0 ? (
                          <tr><td colSpan={8} style={{ ...tdStyle, textAlign: 'center', padding: 40, color: '#94a3b8' }}>No sites found</td></tr>
                        ) : siteData.map((r: any) => (
                          <tr key={r.id} style={{ transition: 'background 0.1s' }} onMouseEnter={(e) => (e.currentTarget.style.background = '#fafafa')} onMouseLeave={(e) => (e.currentTarget.style.background = '')}>
                            <td style={{ ...tdStyle, fontFamily: 'monospace', fontSize: '0.75rem', color: '#94a3b8' }}>{r.id}</td>
                            <td style={{ ...tdStyle, fontWeight: 500 }}>{r.site_code}</td>
                            <td style={tdStyle}>{r.site_name}</td>
                            <td style={tdStyle}>{r.region || '-'}</td>
                            <td style={tdStyle}>{r.segment || '-'}</td>
                            <td style={tdStyle}>{r.location || '-'}</td>
                            <td style={tdStyle}><span style={r.is_active !== false ? badgeSuccessStyle : badgeSecondaryStyle}>{r.is_active !== false ? 'Active' : 'Inactive'}</span></td>
                            <td style={tdStyle}>
                              <div style={{ display: 'flex', gap: 4 }}>
                                <button onClick={() => handleEntityEdit('sites', r)} style={{ padding: '4px 8px', border: '1px solid #e2e8f0', borderRadius: 4, background: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 3, fontSize: '0.688rem', color: '#475569' }}><Edit size={12} />Edit</button>
                                <button onClick={() => handleEntityDelete('sites', r.id, r.site_name)} style={{ padding: '4px 8px', border: '1px solid #fecaca', borderRadius: 4, background: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 3, fontSize: '0.688rem', color: '#dc2626' }}><Trash2 size={12} /></button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* ── Projects ── */}
          {entityTab === 'projects' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
              <div style={cardStyle}>
                <div style={cardHeaderStyle}>
                  <h3 style={cardTitleStyle}><Plus size={15} color="#f59e0b" />{projEditId ? 'Edit Project' : 'Add New Project'}</h3>
                  {projEditId && <Button size="sm" variant="secondary" onClick={() => { setProjForm({}); setProjEditId(null); setProjResult(null) }} style={{ fontSize: '0.75rem', height: 30 }}>Cancel Edit</Button>}
                </div>
                <div style={{ padding: 20 }}>
                  <div style={formGridStyle}>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Project Code *</label><input style={formInputStyle} placeholder="e.g. PRJ-001" value={projForm.project_code || ''} onChange={(e) => setProjForm({ ...projForm, project_code: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Project Name *</label><input style={formInputStyle} placeholder="Project name" value={projForm.project_name || ''} onChange={(e) => setProjForm({ ...projForm, project_name: e.target.value })} /></div>
                    <div style={{ ...formGroupStyle, gridColumn: 'span 2' }}><label style={formLabelStyle}>Description</label><textarea style={formTextareaStyle} placeholder="Project description" value={projForm.project_description || ''} onChange={(e) => setProjForm({ ...projForm, project_description: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Project Type</label><select style={formSelectStyle} value={projForm.project_type || ''} onChange={(e) => setProjForm({ ...projForm, project_type: e.target.value })}><option value="">Select type</option><option value="Migration">Migration</option><option value="Optimization">Optimization</option><option value="Standardization">Standardization</option><option value="New Implementation">New Implementation</option></select></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Manager Email</label><input style={formInputStyle} type="email" placeholder="manager@eaton.com" value={projForm.project_manager_email || ''} onChange={(e) => setProjForm({ ...projForm, project_manager_email: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Manager ID</label><input style={formInputStyle} placeholder="Manager ID" value={projForm.project_manager_id || ''} onChange={(e) => setProjForm({ ...projForm, project_manager_id: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Transition Manager</label><input style={formInputStyle} placeholder="Transition manager name" value={projForm.transition_manager || ''} onChange={(e) => setProjForm({ ...projForm, transition_manager: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Transition Manager ID</label><input style={formInputStyle} placeholder="Transition manager ID" value={projForm.transition_manager_id || ''} onChange={(e) => setProjForm({ ...projForm, transition_manager_id: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Location</label><input style={formInputStyle} placeholder="Location" value={projForm.project_location || ''} onChange={(e) => setProjForm({ ...projForm, project_location: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Status</label><select style={formSelectStyle} value={projForm.status || ''} onChange={(e) => setProjForm({ ...projForm, status: e.target.value })}><option value="">Select status</option><option value="Active">Active</option><option value="In Progress">In Progress</option><option value="Completed">Completed</option><option value="On Hold">On Hold</option></select></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Start Date</label><input style={formInputStyle} type="date" value={projForm.start_date || ''} onChange={(e) => setProjForm({ ...projForm, start_date: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>End Date</label><input style={formInputStyle} type="date" value={projForm.target_end_date || ''} onChange={(e) => setProjForm({ ...projForm, target_end_date: e.target.value })} /></div>
                  </div>
                  <div style={formActionsStyle}>
                    <Button variant="secondary" onClick={() => { setProjForm({}); setProjEditId(null); setProjResult(null) }} style={{ fontSize: '0.75rem', height: 34 }}><RefreshCw size={13} style={{ marginRight: 4 }} />Reset</Button>
                    <Button onClick={() => handleEntitySubmit('projects')} disabled={projSubmitting} style={{ fontSize: '0.75rem', height: 34, background: '#7c3aed', color: '#fff' }}>{projSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Save size={13} style={{ marginRight: 4 }} />}{projEditId ? 'Update Project' : 'Add Project'}</Button>
                  </div>
                  {projResult && <ResultBox type={projResult.type} message={projResult.message} details={projResult.details} />}
                </div>
              </div>
              <div style={cardStyle}>
                <div style={cardHeaderStyle}>
                  <h3 style={cardTitleStyle}><ListChecks size={15} color="#f59e0b" />Projects ({projTotal})</h3>
                  <div style={{ position: 'relative' }}>
                    <Search size={14} style={{ position: 'absolute', left: 10, top: 9, color: '#94a3b8' }} />
                    <input style={{ ...formInputStyle, paddingLeft: 30, width: 220 }} placeholder="Search projects..." value={projSearch} onChange={(e) => setProjSearch(e.target.value)} />
                  </div>
                </div>
                <div style={{ overflowX: 'auto' }}>
                  {entityLoading ? <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}><Loader2 size={22} color="#7c3aed" style={{ animation: 'spin 1s linear infinite' }} /></div> : (
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                      <thead><tr>{['ID', 'Code', 'Name', 'Status', 'Start', 'End', 'Actions'].map(h => <th key={h} style={thStyle}>{h}</th>)}</tr></thead>
                      <tbody>
                        {projData.length === 0 ? <tr><td colSpan={7} style={{ ...tdStyle, textAlign: 'center', padding: 40, color: '#94a3b8' }}>No projects found</td></tr> : projData.map((r: any) => (
                          <tr key={r.id} onMouseEnter={e => e.currentTarget.style.background = '#fafafa'} onMouseLeave={e => e.currentTarget.style.background = ''}>
                            <td style={{ ...tdStyle, fontFamily: 'monospace', fontSize: '0.75rem', color: '#94a3b8' }}>{r.id}</td>
                            <td style={{ ...tdStyle, fontWeight: 500 }}>{r.project_code}</td>
                            <td style={tdStyle}>{r.project_name}</td>
                            <td style={tdStyle}><span style={r.status === 'Active' ? badgeSuccessStyle : r.status === 'Completed' ? badgeInfoStyle : badgeSecondaryStyle}>{r.status || '-'}</span></td>
                            <td style={{ ...tdStyle, fontSize: '0.75rem' }}>{r.start_date ? r.start_date.slice(0, 10) : '-'}</td>
                            <td style={{ ...tdStyle, fontSize: '0.75rem' }}>{r.target_end_date ? r.target_end_date.slice(0, 10) : '-'}</td>
                            <td style={tdStyle}>
                              <div style={{ display: 'flex', gap: 4 }}>
                                <button onClick={() => handleEntityEdit('projects', r)} style={{ padding: '4px 8px', border: '1px solid #e2e8f0', borderRadius: 4, background: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 3, fontSize: '0.688rem', color: '#475569' }}><Edit size={12} />Edit</button>
                                <button onClick={() => handleEntityDelete('projects', r.id, r.project_name)} style={{ padding: '4px 8px', border: '1px solid #fecaca', borderRadius: 4, background: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 3, fontSize: '0.688rem', color: '#dc2626' }}><Trash2 size={12} /></button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* ── Controls ── */}
          {entityTab === 'controls' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
              <div style={cardStyle}>
                <div style={cardHeaderStyle}>
                  <h3 style={cardTitleStyle}><Plus size={15} color="#ef4444" />{ctrlEditId ? 'Edit Control' : 'Add New Control'}</h3>
                  {ctrlEditId && <Button size="sm" variant="secondary" onClick={() => { setCtrlForm({}); setCtrlEditId(null); setCtrlResult(null) }} style={{ fontSize: '0.75rem', height: 30 }}>Cancel Edit</Button>}
                </div>
                <div style={{ padding: 20 }}>
                  <div style={formGridStyle}>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Control Number *</label><input style={formInputStyle} placeholder="e.g. CTRL-001" value={ctrlForm.control_number || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, control_number: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Control Name *</label><input style={formInputStyle} placeholder="Control name" value={ctrlForm.control_name || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, control_name: e.target.value })} /></div>
                    <div style={{ ...formGroupStyle, gridColumn: 'span 2' }}><label style={formLabelStyle}>Description</label><textarea style={formTextareaStyle} placeholder="Control description" value={ctrlForm.control_description || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, control_description: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Process</label><input style={formInputStyle} placeholder="Process" value={ctrlForm.process || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, process: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Control Type</label><select style={formSelectStyle} value={ctrlForm.control_type || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, control_type: e.target.value })}><option value="">Select type</option><option value="Preventive">Preventive</option><option value="Detective">Detective</option><option value="Corrective">Corrective</option></select></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Category</label><input style={formInputStyle} placeholder="Category" value={ctrlForm.control_category || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, control_category: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Frequency</label><select style={formSelectStyle} value={ctrlForm.frequency || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, frequency: e.target.value })}><option value="">Select frequency</option><option value="Daily">Daily</option><option value="Weekly">Weekly</option><option value="Monthly">Monthly</option><option value="Quarterly">Quarterly</option><option value="Annually">Annually</option></select></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>North Star Ownership</label><select style={formSelectStyle} value={ctrlForm.north_star_ownership || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, north_star_ownership: e.target.value })}><option value="">Select</option><option value="Yes">Yes</option><option value="No">No</option></select></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>ARCs Related</label><select style={formSelectStyle} value={ctrlForm.arcs_related || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, arcs_related: e.target.value })}><option value="">Select</option><option value="Yes">Yes</option><option value="No">No</option></select></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>Owner Email</label><input style={formInputStyle} type="email" placeholder="owner@eaton.com" value={ctrlForm.control_owner_email || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, control_owner_email: e.target.value })} /></div>
                    <div style={formGroupStyle}><label style={formLabelStyle}>SOX Control</label><select style={formSelectStyle} value={ctrlForm.is_sox_control || ''} onChange={(e) => setCtrlForm({ ...ctrlForm, is_sox_control: e.target.value })}><option value="">Select</option><option value="Yes">Yes</option><option value="No">No</option></select></div>
                  </div>
                  <div style={formActionsStyle}>
                    <Button variant="secondary" onClick={() => { setCtrlForm({}); setCtrlEditId(null); setCtrlResult(null) }} style={{ fontSize: '0.75rem', height: 34 }}><RefreshCw size={13} style={{ marginRight: 4 }} />Reset</Button>
                    <Button onClick={() => handleEntitySubmit('controls')} disabled={ctrlSubmitting} style={{ fontSize: '0.75rem', height: 34, background: '#7c3aed', color: '#fff' }}>{ctrlSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Save size={13} style={{ marginRight: 4 }} />}{ctrlEditId ? 'Update Control' : 'Add Control'}</Button>
                  </div>
                  {ctrlResult && <ResultBox type={ctrlResult.type} message={ctrlResult.message} details={ctrlResult.details} />}
                </div>
              </div>
              <div style={cardStyle}>
                <div style={cardHeaderStyle}>
                  <h3 style={cardTitleStyle}><ListChecks size={15} color="#ef4444" />Controls ({ctrlTotal})</h3>
                  <div style={{ position: 'relative' }}>
                    <Search size={14} style={{ position: 'absolute', left: 10, top: 9, color: '#94a3b8' }} />
                    <input style={{ ...formInputStyle, paddingLeft: 30, width: 220 }} placeholder="Search controls..." value={ctrlSearch} onChange={(e) => setCtrlSearch(e.target.value)} />
                  </div>
                </div>
                <div style={{ overflowX: 'auto' }}>
                  {entityLoading ? <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}><Loader2 size={22} color="#7c3aed" style={{ animation: 'spin 1s linear infinite' }} /></div> : (
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                      <thead><tr>{['ID', 'Number', 'Name', 'Type', 'Frequency', 'Actions'].map(h => <th key={h} style={thStyle}>{h}</th>)}</tr></thead>
                      <tbody>
                        {ctrlData.length === 0 ? <tr><td colSpan={6} style={{ ...tdStyle, textAlign: 'center', padding: 40, color: '#94a3b8' }}>No controls found</td></tr> : ctrlData.map((r: any) => (
                          <tr key={r.id} onMouseEnter={e => e.currentTarget.style.background = '#fafafa'} onMouseLeave={e => e.currentTarget.style.background = ''}>
                            <td style={{ ...tdStyle, fontFamily: 'monospace', fontSize: '0.75rem', color: '#94a3b8' }}>{r.id}</td>
                            <td style={{ ...tdStyle, fontWeight: 500 }}>{r.control_number}</td>
                            <td style={tdStyle}>{r.control_name}</td>
                            <td style={tdStyle}>{r.control_type || '-'}</td>
                            <td style={tdStyle}>{r.frequency || '-'}</td>
                            <td style={tdStyle}>
                              <div style={{ display: 'flex', gap: 4 }}>
                                <button onClick={() => handleEntityEdit('controls', r)} style={{ padding: '4px 8px', border: '1px solid #e2e8f0', borderRadius: 4, background: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 3, fontSize: '0.688rem', color: '#475569' }}><Edit size={12} />Edit</button>
                                <button onClick={() => handleEntityDelete('controls', r.id, r.control_name)} style={{ padding: '4px 8px', border: '1px solid #fecaca', borderRadius: 4, background: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 3, fontSize: '0.688rem', color: '#dc2626' }}><Trash2 size={12} /></button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ═══ TAB 2: UPDATE REQUESTS ═══ */}
      {mainTab === 'rur' && (
        <div style={cardStyle}>
          <div style={cardHeaderStyle}>
            <h3 style={cardTitleStyle}><FileText size={15} color="#7c3aed" />Submit Record Update Request</h3>
          </div>
          <div style={{ padding: 20 }}>
            <div style={formGridStyle}>
              <div style={formGroupStyle}>
                <label style={formLabelStyle}>Target Entity *</label>
                <select style={formSelectStyle} value={rurEntity} onChange={(e) => { setRurEntity(e.target.value); setRurType(''); setRurFile(null); setRurValidation(null); setRurResult(null) }}>
                  <option value="">Select target...</option>
                  {Object.entries(RUR_CONFIG).map(([key, cfg]) => (
                    <option key={key} value={key}>{cfg.label}</option>
                  ))}
                </select>
              </div>
              <div style={formGroupStyle}>
                <label style={formLabelStyle}>Request Type *</label>
                <select style={formSelectStyle} value={rurType} disabled={!rurEntity} onChange={(e) => { setRurType(e.target.value); setRurValidation(null); setRurResult(null) }}>
                  <option value="">Select request type...</option>
                  {rurEntity && RUR_CONFIG[rurEntity] && Object.entries(RUR_CONFIG[rurEntity].categories).map(([category, types]) => (
                    <optgroup key={category} label={category}>
                      {types.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
                    </optgroup>
                  ))}
                </select>
              </div>
              <div style={{ ...formGroupStyle, gridColumn: 'span 2' }}>
                <label style={formLabelStyle}>Reason / Justification</label>
                <textarea style={formTextareaStyle} placeholder="Explain the reason for this update request..." value={rurReason} onChange={(e) => setRurReason(e.target.value)} />
              </div>

              {/* Template hint */}
              {rurConfig && (
                <div style={{ gridColumn: 'span 2', padding: '10px 14px', borderRadius: 6, background: '#f0f9ff', border: '1px solid #bae6fd', fontSize: '0.813rem' }}>
                  <strong style={{ color: '#0369a1' }}>Required columns:</strong>{' '}
                  <span style={{ color: '#0c4a6e' }}>{rurConfig.columns.join(', ')}</span>
                  <br />
                  <small style={{ color: '#059669' }}>&#10003; Column names are case-insensitive (ID, id, Id all work)</small>
                  {Object.keys(rurConfig.choiceFields).length > 0 && (
                    <>
                      <br />
                      <small style={{ color: '#d97706', fontWeight: 600 }}>Choice fields:{' '}
                        {Object.entries(rurConfig.choiceFields).map(([field, choices]) => `${field} → ${choices.join(' | ')}`).join('; ')}
                      </small>
                    </>
                  )}
                </div>
              )}

              {/* CSV upload with drag & drop */}
              <div style={{ ...formGroupStyle, gridColumn: 'span 2' }}>
                <label style={formLabelStyle}>CSV File *</label>
                <div
                  style={{
                    border: `2px dashed ${rurDragOver ? '#7c3aed' : rurFile ? '#10b981' : '#e2e8f0'}`,
                    borderRadius: 8, padding: '28px 20px', textAlign: 'center',
                    background: rurDragOver ? '#f5f3ff' : rurFile ? '#f0fdf4' : '#fafafa',
                    cursor: 'pointer', transition: 'all 0.15s',
                  }}
                  onClick={() => document.getElementById('rur-file-input')?.click()}
                  onDragOver={(e) => { e.preventDefault(); setRurDragOver(true) }}
                  onDragLeave={() => setRurDragOver(false)}
                  onDrop={(e) => {
                    e.preventDefault(); setRurDragOver(false)
                    const f = e.dataTransfer.files?.[0]
                    if (f && f.name.endsWith('.csv')) handleRURFileSelect(f)
                    else toast.error('Please drop a .csv file')
                  }}
                >
                  <input id="rur-file-input" type="file" accept=".csv" style={{ display: 'none' }} onChange={(e) => handleRURFileSelect(e.target.files?.[0] || null)} />
                  {rurFile ? (
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8 }}>
                      <CheckCircle size={18} color="#10b981" />
                      <span style={{ fontSize: '0.813rem', color: '#047857', fontWeight: 500 }}>{rurFile.name} ({(rurFile.size / 1024).toFixed(1)} KB)</span>
                      <button onClick={(e) => { e.stopPropagation(); handleRURFileSelect(null) }} style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#dc2626' }}><XCircle size={16} /></button>
                    </div>
                  ) : (
                    <div>
                      <Upload size={24} color={rurDragOver ? '#7c3aed' : '#94a3b8'} style={{ margin: '0 auto 8px' }} />
                      <p style={{ fontSize: '0.813rem', color: '#64748b', margin: 0, fontWeight: 500 }}>Click or drag CSV file here</p>
                      {rurConfig && <p style={{ fontSize: '0.688rem', color: '#94a3b8', margin: '4px 0 0' }}>CSV must include: {rurConfig.columns.join(', ')}</p>}
                    </div>
                  )}
                </div>
              </div>

              {/* CSV Validation Result */}
              {rurValidation && (
                <div style={{
                  gridColumn: 'span 2', padding: '12px 14px', borderRadius: 6, fontSize: '0.813rem',
                  background: rurValidation.valid ? '#ecfdf5' : '#fef2f2',
                  border: `1px solid ${rurValidation.valid ? '#a7f3d0' : '#fecaca'}`,
                  color: rurValidation.valid ? '#047857' : '#b91c1c',
                }}>
                  {rurValidation.valid ? (
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                        <CheckCircle size={15} />
                        <strong>CSV is valid</strong>
                      </div>
                      <span>{rurValidation.rowCount} data row{rurValidation.rowCount !== 1 ? 's' : ''} found. Columns matched: {rurValidation.matchedColumns.join(', ')}</span>
                    </div>
                  ) : (
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 6 }}>
                        <XCircle size={15} />
                        <strong>Validation failed</strong>
                      </div>
                      <ul style={{ margin: '0 0 0 16px', padding: 0, listStyle: 'disc' }}>
                        {rurValidation.errors.map((err, i) => <li key={i} style={{ marginBottom: 2 }}>{err}</li>)}
                      </ul>
                      {rurValidation.errors.length >= 10 && <p style={{ margin: '4px 0 0', fontStyle: 'italic' }}>...and more errors (showing first 10)</p>}
                      {rurValidation.validRows > 0 && <p style={{ margin: '4px 0 0', color: '#92400e' }}>{rurValidation.validRows} of {rurValidation.rowCount} rows are valid</p>}
                      {rurValidation.headers.length > 0 && (
                        <p style={{ margin: '6px 0 0', fontSize: '0.688rem', color: '#6b7280' }}>
                          Your CSV headers: {rurValidation.headers.join(', ')}
                        </p>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>
            <div style={formActionsStyle}>
              <Button variant="secondary" onClick={() => { setRurEntity(''); setRurType(''); setRurReason(''); setRurFile(null); setRurResult(null); setRurValidation(null) }} style={{ fontSize: '0.75rem', height: 34 }}><RefreshCw size={13} style={{ marginRight: 4 }} />Reset</Button>
              <Button onClick={handleRURSubmit} disabled={rurSubmitting || (rurValidation !== null && !rurValidation.valid)} style={{ fontSize: '0.75rem', height: 34, background: '#7c3aed', color: '#fff' }}>{rurSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Send size={13} style={{ marginRight: 4 }} />}Submit Request</Button>
            </div>
            {rurResult && <ResultBox type={rurResult.type} message={rurResult.message} details={rurResult.details} />}
          </div>
        </div>
      )}

      {/* ═══ TAB 3: ACTIVITY OPERATIONS ═══ */}
      {mainTab === 'activity-ops' && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 18 }}>
          {/* MEC Toggle */}
          <div style={cardStyle}>
            <div style={cardHeaderStyle}><h3 style={cardTitleStyle}><ToggleRight size={15} color="#8b5cf6" />MEC Scope Toggle</h3></div>
            <div style={{ padding: 20 }}>
              <p style={{ fontSize: '0.75rem', color: '#64748b', marginBottom: 14 }}>Toggle MEC scope for a single activity by its ID.</p>
              <div style={formGroupStyle}>
                <label style={formLabelStyle}>Activity ID</label>
                <input style={formInputStyle} type="number" placeholder="Enter activity ID" value={mecActivityId} onChange={(e) => setMecActivityId(e.target.value)} />
              </div>
              <div style={{ marginTop: 14 }}>
                <Button onClick={handleMecToggle} style={{ fontSize: '0.75rem', height: 34, background: '#7c3aed', color: '#fff', width: '100%' }}><ToggleRight size={13} style={{ marginRight: 4 }} />Toggle MEC</Button>
              </div>
              {mecResult && <ResultBox type={mecResult.type} message={mecResult.message} details={mecResult.details} />}
            </div>
          </div>

          {/* Bulk MEC Toggle */}
          <div style={cardStyle}>
            <div style={cardHeaderStyle}><h3 style={cardTitleStyle}><ListChecks size={15} color="#06b6d4" />Bulk MEC Toggle</h3></div>
            <div style={{ padding: 20 }}>
              <p style={{ fontSize: '0.75rem', color: '#64748b', marginBottom: 14 }}>Add or remove MEC scope for multiple activities at once.</p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                <div style={formGroupStyle}>
                  <label style={formLabelStyle}>Activity IDs (comma-separated)</label>
                  <input style={formInputStyle} placeholder="e.g. 12345, 12346, 12347" value={bulkMecIds} onChange={(e) => setBulkMecIds(e.target.value)} />
                </div>
                <div style={formGroupStyle}>
                  <label style={formLabelStyle}>Action</label>
                  <select style={formSelectStyle} value={bulkMecAction} onChange={(e) => setBulkMecAction(e.target.value)}>
                    <option value="true">Add to MEC Scope</option>
                    <option value="false">Remove from MEC Scope</option>
                  </select>
                </div>
              </div>
              <div style={{ marginTop: 14 }}>
                <Button onClick={handleBulkMec} style={{ fontSize: '0.75rem', height: 34, background: '#7c3aed', color: '#fff', width: '100%' }}><ListChecks size={13} style={{ marginRight: 4 }} />Apply Bulk Toggle</Button>
              </div>
              {bulkMecResult && <ResultBox type={bulkMecResult.type} message={bulkMecResult.message} />}
            </div>
          </div>

          {/* Copy to Work Transition */}
          <div style={cardStyle}>
            <div style={cardHeaderStyle}><h3 style={cardTitleStyle}><Copy size={15} color="#f59e0b" />Copy to Work Transition</h3></div>
            <div style={{ padding: 20 }}>
              <p style={{ fontSize: '0.75rem', color: '#64748b', marginBottom: 14 }}>Copy an activity record to the Work Transition table.</p>
              <div style={formGroupStyle}>
                <label style={formLabelStyle}>Activity ID</label>
                <input style={formInputStyle} type="number" placeholder="Enter activity ID" value={copyWtId} onChange={(e) => setCopyWtId(e.target.value)} />
              </div>
              <div style={{ marginTop: 14 }}>
                <Button onClick={handleCopyToWT} style={{ fontSize: '0.75rem', height: 34, background: '#7c3aed', color: '#fff', width: '100%' }}><ArrowLeftRight size={13} style={{ marginRight: 4 }} />Copy to WT</Button>
              </div>
              {copyWtResult && <ResultBox type={copyWtResult.type} message={copyWtResult.message} details={copyWtResult.details} />}
            </div>
          </div>

          {/* Create New Activity */}
          <div style={cardStyle}>
            <div style={cardHeaderStyle}><h3 style={cardTitleStyle}><PlusCircle size={15} color="#10b981" />Create New Activity</h3></div>
            <div style={{ padding: 20 }}>
              <p style={{ fontSize: '0.75rem', color: '#64748b', marginBottom: 14 }}>Create a new activity from the work transition scope.</p>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
                <div style={formGroupStyle}><label style={formLabelStyle}>Site Code *</label><input style={formInputStyle} placeholder="Site code" value={newActForm.site_code || ''} onChange={(e) => setNewActForm({ ...newActForm, site_code: e.target.value })} /></div>
                <div style={formGroupStyle}><label style={formLabelStyle}>Activity Type *</label><select style={formSelectStyle} value={newActForm.activity_type || ''} onChange={(e) => setNewActForm({ ...newActForm, activity_type: e.target.value })}><option value="">Select</option><option value="JE">JE</option><option value="Reconciliation">Reconciliation</option><option value="Report">Report</option><option value="Other">Other</option></select></div>
                <div style={formGroupStyle}><label style={formLabelStyle}>Sub Activity</label><input style={formInputStyle} placeholder="Sub activity" value={newActForm.sub_activity || ''} onChange={(e) => setNewActForm({ ...newActForm, sub_activity: e.target.value })} /></div>
                <div style={formGroupStyle}><label style={formLabelStyle}>Frequency</label><select style={formSelectStyle} value={newActForm.frequency || ''} onChange={(e) => setNewActForm({ ...newActForm, frequency: e.target.value })}><option value="">Select</option><option value="Daily">Daily</option><option value="Weekly">Weekly</option><option value="Monthly">Monthly</option><option value="Quarterly">Quarterly</option><option value="Annual">Annual</option></select></div>
                <div style={{ ...formGroupStyle, gridColumn: 'span 2' }}><label style={formLabelStyle}>Description</label><input style={formInputStyle} placeholder="Description" value={newActForm.description || ''} onChange={(e) => setNewActForm({ ...newActForm, description: e.target.value })} /></div>
                <div style={formGroupStyle}><label style={formLabelStyle}>Owner Name</label><input style={formInputStyle} placeholder="Owner" value={newActForm.owner || ''} onChange={(e) => setNewActForm({ ...newActForm, owner: e.target.value })} /></div>
                <div style={formGroupStyle}><label style={formLabelStyle}>Owner Email</label><input style={formInputStyle} type="email" placeholder="owner@eaton.com" value={newActForm.owner_email || ''} onChange={(e) => setNewActForm({ ...newActForm, owner_email: e.target.value })} /></div>
                <div style={formGroupStyle}><label style={formLabelStyle}>Region</label><select style={formSelectStyle} value={newActForm.region || ''} onChange={(e) => setNewActForm({ ...newActForm, region: e.target.value })}><option value="">Select region</option><option value="Asia Pac">Asia Pac</option><option value="North America">North America</option><option value="Europe">Europe</option><option value="South America">South America</option></select></div>
              </div>
              <div style={{ marginTop: 14 }}>
                <Button onClick={handleNewActivity} style={{ fontSize: '0.75rem', height: 34, background: '#7c3aed', color: '#fff', width: '100%' }}><PlusCircle size={13} style={{ marginRight: 4 }} />Create Activity</Button>
              </div>
              {newActResult && <ResultBox type={newActResult.type} message={newActResult.message} details={newActResult.details} />}
            </div>
          </div>
        </div>
      )}

      {/* ═══ TAB 4: BULK UPLOAD ═══ */}
      {mainTab === 'bulk' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 18 }}>
          <div style={cardStyle}>
            <div style={cardHeaderStyle}><h3 style={cardTitleStyle}><Upload size={15} color="#7c3aed" />Bulk Upload</h3></div>
            <div style={{ padding: 20 }}>
              <p style={{ fontSize: '0.75rem', color: '#64748b', marginBottom: 14 }}>Upload a CSV file to create or update records in bulk.</p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                <div style={formGroupStyle}>
                  <label style={formLabelStyle}>Entity Type *</label>
                  <select style={formSelectStyle} value={bulkEntity} onChange={(e) => setBulkEntity(e.target.value)}>
                    <option value="">Select entity...</option>
                    <option value="employees">Employees</option>
                    <option value="sites">Sites</option>
                    <option value="projects">Projects</option>
                    <option value="controls">Controls</option>
                  </select>
                </div>
                <div style={formGroupStyle}>
                  <label style={formLabelStyle}>Operation *</label>
                  <select style={formSelectStyle} value={bulkOperation} onChange={(e) => setBulkOperation(e.target.value)}>
                    <option value="create">Create New Records</option>
                    <option value="update">Update Existing Records</option>
                  </select>
                </div>
                <div style={formGroupStyle}>
                  <label style={formLabelStyle}>CSV File *</label>
                  <div
                    style={{
                      border: `2px dashed ${bulkFile ? '#10b981' : '#e2e8f0'}`,
                      borderRadius: 8, padding: '28px 20px', textAlign: 'center',
                      background: bulkFile ? '#f0fdf4' : '#fafafa',
                      cursor: 'pointer', transition: 'all 0.15s',
                    }}
                    onClick={() => document.getElementById('bulk-file-input')?.click()}
                    onDragOver={(e) => { e.preventDefault(); e.currentTarget.style.borderColor = '#7c3aed'; e.currentTarget.style.background = '#f5f3ff' }}
                    onDragLeave={(e) => { e.currentTarget.style.borderColor = bulkFile ? '#10b981' : '#e2e8f0'; e.currentTarget.style.background = bulkFile ? '#f0fdf4' : '#fafafa' }}
                    onDrop={(e) => {
                      e.preventDefault()
                      e.currentTarget.style.borderColor = '#e2e8f0'; e.currentTarget.style.background = '#fafafa'
                      const f = e.dataTransfer.files?.[0]
                      if (f && f.name.endsWith('.csv')) setBulkFile(f)
                      else toast.error('Please drop a .csv file')
                    }}
                  >
                    <input id="bulk-file-input" type="file" accept=".csv" style={{ display: 'none' }} onChange={(e) => setBulkFile(e.target.files?.[0] || null)} />
                    {bulkFile ? (
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8 }}>
                        <CheckCircle size={18} color="#10b981" />
                        <span style={{ fontSize: '0.813rem', color: '#047857', fontWeight: 500 }}>{bulkFile.name} ({(bulkFile.size / 1024).toFixed(1)} KB)</span>
                        <button onClick={(e) => { e.stopPropagation(); setBulkFile(null) }} style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#dc2626' }}><XCircle size={16} /></button>
                      </div>
                    ) : (
                      <div><Upload size={24} color="#94a3b8" style={{ margin: '0 auto 8px' }} /><p style={{ fontSize: '0.813rem', color: '#64748b', margin: 0, fontWeight: 500 }}>Click or drag CSV file here</p></div>
                    )}
                  </div>
                </div>
              </div>
              <div style={{ marginTop: 16 }}>
                <Button onClick={handleBulkUpload} disabled={bulkSubmitting} style={{ fontSize: '0.75rem', height: 36, background: '#7c3aed', color: '#fff', width: '100%' }}>{bulkSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Upload size={13} style={{ marginRight: 4 }} />}Upload & Process</Button>
              </div>
              {bulkResult && <ResultBox type={bulkResult.type} message={bulkResult.message} details={bulkResult.details} />}
            </div>
          </div>

          {/* Column Reference */}
          <div style={cardStyle}>
            <div style={cardHeaderStyle}><h3 style={cardTitleStyle}><Info size={15} color="#06b6d4" />CSV Column Reference</h3></div>
            <div style={{ padding: 20 }}>
              <div style={{ fontSize: '0.75rem', color: '#475569', lineHeight: 1.7 }}>
                <p style={{ fontWeight: 600, marginBottom: 8 }}>Required columns by entity:</p>
                <div style={{ marginBottom: 12 }}>
                  <span style={badgeInfoStyle}>Employees</span>
                  <p style={{ margin: '4px 0 0', fontSize: '0.688rem', color: '#64748b' }}>employee_number, employee_name, employee_email, user_type, location, manager_email</p>
                </div>
                <div style={{ marginBottom: 12 }}>
                  <span style={{ ...badgeInfoStyle, background: '#f0fdfa', color: '#0d9488', borderColor: '#99f6e4' }}>Sites</span>
                  <p style={{ margin: '4px 0 0', fontSize: '0.688rem', color: '#64748b' }}>site_code, site_name, site, region, segment, sector, division, zone, country, location, controller_id, controller_name, site_controller_email, tm_email, pm_email</p>
                </div>
                <div style={{ marginBottom: 12 }}>
                  <span style={badgeWarningStyle}>Projects</span>
                  <p style={{ margin: '4px 0 0', fontSize: '0.688rem', color: '#64748b' }}>project_code, project_name, project_description, project_type, project_manager_email, project_manager_id, transition_manager, transition_manager_id, project_location, status, start_date, target_end_date</p>
                </div>
                <div style={{ marginBottom: 12 }}>
                  <span style={badgeDangerStyle}>Controls</span>
                  <p style={{ margin: '4px 0 0', fontSize: '0.688rem', color: '#64748b' }}>control_number, control_name, control_description, process, control_type, control_category, frequency, north_star_ownership, arcs_related, control_owner_email, is_sox_control</p>
                </div>
                <div style={{ padding: 10, background: '#fffbeb', borderRadius: 6, border: '1px solid #fcd34d', marginTop: 12, fontSize: '0.688rem', color: '#92400e' }}>
                  <strong>Tip:</strong> For updates, include the record ID column. The first row must be headers. Save as UTF-8 CSV.
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ═══ TAB 5: GENERAL REQUESTS ═══ */}
      {mainTab === 'general' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          <div style={cardStyle}>
            <div style={cardHeaderStyle}><h3 style={cardTitleStyle}><Headphones size={15} color="#7c3aed" />Submit General Request</h3></div>
            <div style={{ padding: 20 }}>
              <div style={formGridStyle}>
                <div style={formGroupStyle}><label style={formLabelStyle}>Title *</label><input style={formInputStyle} placeholder="Request title" value={genForm.title || ''} onChange={(e) => setGenForm({ ...genForm, title: e.target.value })} /></div>
                <div style={formGroupStyle}>
                  <label style={formLabelStyle}>Category *</label>
                  <select style={formSelectStyle} value={genForm.category || ''} onChange={(e) => setGenForm({ ...genForm, category: e.target.value })}>
                    <option value="">Select...</option>
                    <optgroup label="User Management">
                      <option value="AddNewUser">AddNewUser</option>
                      <option value="EditUser">EditUser</option>
                      <option value="OffboardUser">OffboardUser</option>
                    </optgroup>
                    <optgroup label="Site Management">
                      <option value="AddNewSite">AddNewSite</option>
                      <option value="EditSite">EditSite</option>
                      <option value="OffboardSite">OffboardSite</option>
                    </optgroup>
                    <optgroup label="Project Management">
                      <option value="AddNewProject">AddNewProject</option>
                      <option value="EditProject">EditProject</option>
                      <option value="OffboardProject">OffboardProject</option>
                    </optgroup>
                    <optgroup label="Control Management">
                      <option value="AddNewControl">AddNewControl</option>
                      <option value="EditControl">EditControl</option>
                      <option value="OffboardControl">OffboardControl</option>
                    </optgroup>
                    <optgroup label="Bulk Operations">
                      <option value="MassiveUpload">MassiveUpload</option>
                      <option value="MassiveEdit">MassiveEdit</option>
                    </optgroup>
                    <optgroup label="Other">
                      <option value="General">General</option>
                      <option value="Other">Other</option>
                    </optgroup>
                  </select>
                </div>
                <div style={formGroupStyle}>
                  <label style={formLabelStyle}>Priority</label>
                  <select style={formSelectStyle} value={genForm.priority || 'Normal'} onChange={(e) => setGenForm({ ...genForm, priority: e.target.value })}>
                    <option value="Normal">Normal</option>
                    <option value="High">High</option>
                    <option value="Low">Low</option>
                    <option value="Urgent">Urgent</option>
                  </select>
                </div>
                <div style={{ ...formGroupStyle, gridColumn: 'span 2' }}>
                  <label style={formLabelStyle}>Description</label>
                  <textarea style={formTextareaStyle} placeholder="Describe your request in detail..." rows={4} value={genForm.description || ''} onChange={(e) => setGenForm({ ...genForm, description: e.target.value })} />
                </div>
              </div>
              <div style={formActionsStyle}>
                <Button variant="secondary" onClick={() => { setGenForm({}); setGenResult(null) }} style={{ fontSize: '0.75rem', height: 34 }}><RefreshCw size={13} style={{ marginRight: 4 }} />Reset</Button>
                <Button onClick={handleGenSubmit} disabled={genSubmitting} style={{ fontSize: '0.75rem', height: 34, background: '#7c3aed', color: '#fff' }}>{genSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Send size={13} style={{ marginRight: 4 }} />}Submit Request</Button>
              </div>
              {genResult && <ResultBox type={genResult.type} message={genResult.message} details={genResult.details} />}
            </div>
          </div>

          {/* Recent Requests Table */}
          <div style={cardStyle}>
            <div style={cardHeaderStyle}><h3 style={cardTitleStyle}><FileSpreadsheet size={15} color="#64748b" />Recent Requests ({genData.length})</h3></div>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead><tr>{['Req #', 'Title', 'Category', 'Priority', 'Status', 'Date'].map(h => <th key={h} style={thStyle}>{h}</th>)}</tr></thead>
                <tbody>
                  {genData.length === 0 ? (
                    <tr><td colSpan={6} style={{ ...tdStyle, textAlign: 'center', padding: 40, color: '#94a3b8' }}><Inbox size={24} style={{ margin: '0 auto 8px', display: 'block', opacity: 0.4 }} />No requests found</td></tr>
                  ) : genData.map((r: any) => (
                    <tr key={r.id} onMouseEnter={e => e.currentTarget.style.background = '#fafafa'} onMouseLeave={e => e.currentTarget.style.background = ''}>
                      <td style={{ ...tdStyle, fontFamily: 'monospace', fontSize: '0.75rem', color: '#7c3aed', fontWeight: 500 }}>{r.request_number || r.id}</td>
                      <td style={{ ...tdStyle, fontWeight: 500 }}>{r.title}</td>
                      <td style={tdStyle}>{r.category || '-'}</td>
                      <td style={tdStyle}>
                        <span style={r.priority === 'Urgent' ? badgeDangerStyle : r.priority === 'High' ? badgeWarningStyle : r.priority === 'Medium' ? badgeInfoStyle : badgeSecondaryStyle}>
                          {r.priority || 'Normal'}
                        </span>
                      </td>
                      <td style={tdStyle}>
                        <span style={r.status === 'Completed' || r.status === 'Resolved' ? badgeSuccessStyle : r.status === 'In Progress' ? badgeInfoStyle : badgeSecondaryStyle}>
                          {r.status || 'Open'}
                        </span>
                      </td>
                      <td style={{ ...tdStyle, fontSize: '0.75rem', color: '#94a3b8' }}>{r.created_at ? new Date(r.created_at).toLocaleDateString() : '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* ═══ TAB 6: AUDIT LOG ═══ */}
      {mainTab === 'audit' && (
        <div style={cardStyle}>
          <div style={cardHeaderStyle}>
            <h3 style={cardTitleStyle}><ClipboardList size={15} color="#64748b" />Audit Trail</h3>
            <div style={{ display: 'flex', gap: 8 }}>
              <select style={{ ...formSelectStyle, width: 160 }} value={auditTable} onChange={(e) => setAuditTable(e.target.value)}>
                <option value="">All Tables</option>
                <option value="employees">employees</option>
                <option value="sites">sites</option>
                <option value="projects">projects</option>
                <option value="controls">controls</option>
                <option value="activities_central_repository">activities_central_repository</option>
                <option value="work_transitions">work_transitions</option>
                <option value="general_requests">general_requests</option>
              </select>
              <select style={{ ...formSelectStyle, width: 140 }} value={auditAction} onChange={(e) => setAuditAction(e.target.value)}>
                <option value="">All Actions</option>
                <option value="CREATE">CREATE</option>
                <option value="UPDATE">UPDATE</option>
                <option value="DELETE">DELETE</option>
              </select>
              <Button variant="secondary" onClick={loadAuditLog} style={{ fontSize: '0.75rem', height: 36 }}><RefreshCw size={13} style={{ marginRight: 4 }} />Refresh</Button>
            </div>
          </div>
          <div style={{ overflowX: 'auto' }}>
            {auditLoading ? (
              <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}><Loader2 size={22} color="#7c3aed" style={{ animation: 'spin 1s linear infinite' }} /></div>
            ) : (
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead><tr>{['ID', 'Table', 'Record', 'Action', 'Changed Fields', 'User', 'Timestamp'].map(h => <th key={h} style={thStyle}>{h}</th>)}</tr></thead>
                <tbody>
                  {auditData.length === 0 ? (
                    <tr><td colSpan={7} style={{ ...tdStyle, textAlign: 'center', padding: 40, color: '#94a3b8' }}><Inbox size={24} style={{ margin: '0 auto 8px', display: 'block', opacity: 0.4 }} />No audit records found</td></tr>
                  ) : auditData.map((r: any) => (
                    <tr key={r.id} onMouseEnter={e => e.currentTarget.style.background = '#fafafa'} onMouseLeave={e => e.currentTarget.style.background = ''}>
                      <td style={{ ...tdStyle, fontFamily: 'monospace', fontSize: '0.75rem', color: '#94a3b8' }}>{r.id}</td>
                      <td style={tdStyle}><span style={badgeInfoStyle}>{r.table_name}</span></td>
                      <td style={{ ...tdStyle, fontFamily: 'monospace', fontSize: '0.75rem' }}>{r.record_id}</td>
                      <td style={tdStyle}>
                        <span style={r.action === 'CREATE' || r.action === 'BULK_CREATE' ? badgeSuccessStyle : r.action === 'DELETE' ? badgeDangerStyle : badgeWarningStyle}>
                          {r.action}
                        </span>
                      </td>
                      <td style={{ ...tdStyle, fontSize: '0.75rem', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{r.changed_fields || '-'}</td>
                      <td style={{ ...tdStyle, fontSize: '0.75rem' }}>{r.user_email || '-'}</td>
                      <td style={{ ...tdStyle, fontSize: '0.75rem', color: '#94a3b8' }}>{r.created_at ? new Date(r.created_at).toLocaleString() : '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      )}
    </div>
  )
}