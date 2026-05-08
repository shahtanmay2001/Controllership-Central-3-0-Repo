import { useEffect, useState, useRef, useCallback } from 'react'
import { api } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter,
} from '@/components/ui/dialog'
import {
  Eye, Flag, Download, Filter, RotateCcw, Loader2,
  ChevronLeft, ChevronRight, Inbox, ListChecks,
  ArrowRight, FileSpreadsheet,
} from 'lucide-react'
import { toast } from 'sonner'
import * as XLSX from 'xlsx'

/* --------------------------------------------------------------
   CONSTANTS
-------------------------------------------------------------- */

const REGIONS = ['Asia Pac', 'North America', 'Europe', 'South America']
const PAGE_SIZES = [25, 50, 100, 200]

const UPDATABLE_FIELDS = [
  { key: 'first_owner', label: 'First Owner' },
  { key: 'site_name', label: 'Site Name' },
  { key: 'region', label: 'Region' },
  { key: 'segment', label: 'Segment' },
  { key: 'activity_description', label: 'Activity Description' },
  { key: 'activity_type', label: 'Activity Type' },
  { key: 'sop_link', label: 'SOP Link' },
  { key: 'frequency', label: 'Frequency' },
  { key: 'status', label: 'Status' },
  { key: 'is_month_end', label: 'In Month End Checklist' },
  { key: 'is_critical', label: 'Is Critical' },
  { key: 'second_owner', label: 'Second Owner' },
  { key: 'controller_name', label: 'Controller Name' },
  { key: 'current_team_owner', label: 'Current Team Owner' },
  { key: 'activity_location', label: 'Activity Location' },
  { key: 'total_estimated_time', label: 'Total Estimated Time' },
  { key: 'control_id', label: 'Control ID' },
  { key: 'employee_id', label: 'Employee ID' },
]

const FIELD_OPTIONS: Record<string, string[]> = {
  region: ['Africa', 'Asia Pac', 'Europe', 'Middle East', 'N/A', 'North America', 'South America'],
  segment: ['MGNA', 'AEROSPACE', 'ES AMERICAS PCS', 'ES AMERICAS ARS', 'ES AMERICAS ESS', 'ESA HQ', 'GEIS', 'CORPORATE', 'ELECTRICAL GLOBAL', 'VEHICLE', 'eMOBILITY', 'N/A', 'ELECTRICAL AMERICAS', 'ES AMERICAS', 'HYDRAULICS'],
  frequency: ['Annual', 'Daily', 'Monthly', 'On Demand', 'Quarterly', 'Semi-Annual', 'Weekly', 'Yearly'],
  status: ['Active', 'Inactive', 'Completed', 'On Hold'],
  is_month_end: ['Yes', 'No'],
  is_critical: ['Yes', 'No'],
  activity_type: ['Accounting', 'Analysis', 'Close', 'Compliance', 'Control', 'Interco', 'JDE / SAP', 'Reporting', 'Tax', 'Treasury'],
  activity_location: ['NAC', 'COS', 'IND', 'PUN', 'N/A'],
}

const ISSUE_CATEGORIES = [
  { value: 'Data Issue', label: 'Data Issue (incorrect/missing info)' },
  { value: 'Ownership Change', label: 'Ownership Change' },
  { value: 'Activity Reassignment', label: 'Activity Reassignment' },
  { value: 'Location Change', label: 'Location/Site Change' },
  { value: 'Process/SOP Issue', label: 'Process/SOP Issue' },
  { value: 'Time/Schedule Change', label: 'Time/Schedule Change' },
  { value: 'Activity No Longer Needed', label: 'Activity No Longer Needed' },
  { value: 'Activity Deferred', label: 'Activity Deferred' },
  { value: 'Resource Availability', label: 'Resource Availability' },
  { value: 'System Access', label: 'System Access Issue' },
  { value: 'Duplicate', label: 'Duplicate Activity' },
  { value: 'Other', label: 'Other' },
]

/* --------------------------------------------------------------
   STATUS BADGE
-------------------------------------------------------------- */

const badgeStyles: Record<string, { bg: string; color: string; border: string }> = {
  Pending:        { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
  'In Progress':  { bg: '#f0f9ff', color: '#0369a1', border: '#7dd3fc' },
  Completed:      { bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  Approved:       { bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  Rejected:       { bg: '#fff1f2', color: '#be123c', border: '#fda4af' },
  'Not Started':  { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' },
  Submitted:      { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
  'Go-Live Ready':{ bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  Active:         { bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  Inactive:       { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' },
  'In Transition':{ bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
  'On Hold':      { bg: '#f0f9ff', color: '#0369a1', border: '#7dd3fc' },
}

function StatusBadge({ status }: { status: string }) {
  const s = badgeStyles[status] || { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' }
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center',
      padding: '4px 10px', borderRadius: 9999,
      fontSize: '0.75rem', fontWeight: 500, letterSpacing: '0.01em', whiteSpace: 'nowrap',
      background: s.bg, color: s.color, border: `1px solid ${s.border}`,
    }}>{status || '-'}</span>
  )
}

function CriticalBadge({ value }: { value: boolean }) {
  return value
    ? <span style={{ display: 'inline-flex', alignItems: 'center', padding: '4px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: '#fff1f2', color: '#be123c', border: '1px solid #fda4af' }}>Yes</span>
    : <span style={{ display: 'inline-flex', alignItems: 'center', padding: '4px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: '#f1f5f9', color: '#475569', border: '1px solid #e2e8f0' }}>No</span>
}

function truncateText(text: string | null | undefined, max: number) {
  if (!text) return '-'
  return text.length > max ? text.slice(0, max) + '...' : text
}

/* --------------------------------------------------------------
   MAIN COMPONENT
-------------------------------------------------------------- */

export default function ActivitiesPage() {
  // Data & pagination (server-side via DT endpoint)
  const [activities, setActivities] = useState<any[]>([])
  const [recordsTotal, setRecordsTotal] = useState(0)
  const [recordsFiltered, setRecordsFiltered] = useState(0)
  const [page, setPage] = useState(0) // 0-based start index for DT
  const [pageSize, setPageSize] = useState(50)
  const [loading, setLoading] = useState(false)
  const [draw, setDraw] = useState(1)

  // Filters
  const [search, setSearch] = useState('')
  const [siteFilter, setSiteFilter] = useState('')
  const [regionFilter, setRegionFilter] = useState('')
  const [criticalFilter, setCriticalFilter] = useState('')

  // Sorting
  const [sortCol, setSortCol] = useState(0)
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc')

  // View modal
  const [viewActivity, setViewActivity] = useState<any>(null)
  const [viewOpen, setViewOpen] = useState(false)
  const [viewLoading, setViewLoading] = useState(false)

  // Report modal
  const [reportActivity, setReportActivity] = useState<any>(null)
  const [reportOpen, setReportOpen] = useState(false)
  const [issueCategory, setIssueCategory] = useState('')
  const [issuePriority, setIssuePriority] = useState('Normal')
  const [issueDescription, setIssueDescription] = useState('')
  const [selectedFields, setSelectedFields] = useState<string[]>([])
  const [fieldValues, setFieldValues] = useState<Record<string, { current: string; expected: string }>>({})
  const [supportFile, setSupportFile] = useState<File | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  // Export
  const [exporting, setExporting] = useState(false)

  /* -- Load activities via DT endpoint (server-side) -- */
  const loadActivities = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, unknown> = {
        draw,
        start: page,
        length: pageSize,
        'order[0][column]': sortCol,
        'order[0][dir]': sortDir,
        'search[value]': search,
      }
      if (siteFilter) params.site_code = siteFilter
      if (regionFilter) params.region = regionFilter
      if (criticalFilter) params.is_critical = criticalFilter

      const res = await api.getActivitiesDT(params)
      setActivities(res.data || [])
      setRecordsTotal(res.recordsTotal || 0)
      setRecordsFiltered(res.recordsFiltered || 0)
    } catch (err: any) {
      toast.error('Failed to load activities: ' + err.message)
    } finally {
      setLoading(false)
    }
  }, [draw, page, pageSize, sortCol, sortDir, search, siteFilter, regionFilter, criticalFilter])

  useEffect(() => { loadActivities() }, [loadActivities])

  const handleApplyFilters = () => { setPage(0); setDraw(d => d + 1) }
  const handleReset = () => {
    setSearch(''); setSiteFilter(''); setRegionFilter(''); setCriticalFilter('')
    setPage(0); setDraw(d => d + 1)
  }

  const handleSort = (colIndex: number) => {
    if (sortCol === colIndex) {
      setSortDir(d => d === 'asc' ? 'desc' : 'asc')
    } else {
      setSortCol(colIndex); setSortDir('asc')
    }
    setPage(0); setDraw(d => d + 1)
  }

  const handlePageChange = (newStart: number) => { setPage(newStart); setDraw(d => d + 1) }
  const handlePageSizeChange = (size: number) => { setPageSize(size); setPage(0); setDraw(d => d + 1) }

  const currentPage = Math.floor(page / pageSize) + 1
  const totalPages = Math.ceil(recordsFiltered / pageSize)

  /* -- View Activity -- */
  const handleView = async (id: number) => {
    setViewLoading(true)
    setViewOpen(true)
    try {
      const res = await api.getActivity(id)
      setViewActivity(res.data || res)
    } catch (err: any) {
      toast.error('Failed to load activity: ' + err.message)
      setViewOpen(false)
    } finally {
      setViewLoading(false)
    }
  }

  /* -- Report Issue -- */
  const handleReportOpen = (activity: any) => {
    setReportActivity(activity)
    setIssueCategory(''); setIssuePriority('Normal'); setIssueDescription('')
    setSelectedFields([]); setFieldValues({}); setSupportFile(null)
    setReportOpen(true)
  }

  const toggleField = (key: string) => {
    setSelectedFields(prev => {
      if (prev.includes(key)) {
        const next = prev.filter(k => k !== key)
        setFieldValues(fv => { const copy = { ...fv }; delete copy[key]; return copy })
        return next
      }
      // Auto-fill current value from activity
      const currentVal = reportActivity?.[key]
      const displayCurrent = (key === 'is_critical' || key === 'is_month_end')
        ? (currentVal ? 'Yes' : 'No')
        : String(currentVal || '')
      setFieldValues(fv => ({ ...fv, [key]: { current: displayCurrent, expected: '' } }))
      return [...prev, key]
    })
  }

  const updateFieldValue = (key: string, type: 'current' | 'expected', value: string) => {
    setFieldValues(fv => ({ ...fv, [key]: { ...fv[key], [type]: value } }))
  }

  const handleReportSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!reportActivity) { toast.error('Activity not selected.'); return }
    if (!issueCategory) { toast.error('Please select a request category'); return }
    if (selectedFields.length === 0) { toast.error('Please select at least one field to update'); return }
    // Check all expected values filled
    for (const key of selectedFields) {
      const val = fieldValues[key]?.expected
      if (!val || !val.trim()) {
        const field = UPDATABLE_FIELDS.find(f => f.key === key)
        toast.error(`Please provide an expected value for "${field?.label}"`)
        return
      }
    }
    if (!issueDescription.trim()) { toast.error('Please enter a description'); return }

    setSubmitting(true)
    try {
      const formData = new FormData()
      formData.append('activity_id', String(reportActivity.id))
      formData.append('line_number', String(reportActivity.line_number || ''))
      formData.append('activity_name', reportActivity.title || reportActivity.activity_type || '')
      formData.append('activity_type', reportActivity.activity_type || '')
      formData.append('activity_details', reportActivity.title || reportActivity.activity_type || '')
      formData.append('site_code', reportActivity.site_code || '')
      formData.append('site', reportActivity.site_name || '')
      formData.append('region', reportActivity.region || '')
      formData.append('segment', reportActivity.segment || '')
      formData.append('employee_id', String(reportActivity.employee_id || ''))
      formData.append('first_owner', reportActivity.first_owner || '')
      formData.append('control_id', reportActivity.control_id || '')
      formData.append('crm_id', reportActivity.crm_id || '')
      formData.append('request_category', issueCategory)
      formData.append('priority', issuePriority)
      formData.append('issue_description', issueDescription)
      formData.append('fields_to_update', JSON.stringify(selectedFields))

      const currentValues: Record<string, string> = {}
      const expectedValues: Record<string, string> = {}
      selectedFields.forEach(k => {
        currentValues[k] = fieldValues[k]?.current || ''
        expectedValues[k] = fieldValues[k]?.expected || ''
      })
      formData.append('current_value', JSON.stringify(currentValues))
      formData.append('expected_value', JSON.stringify(expectedValues))

      if (supportFile) formData.append('file', supportFile)

      const res = await api.reportActivityIssue(formData)
      toast.success(`Request ${res.data?.request_number || ''} submitted successfully!`)
      setReportOpen(false)
    } catch (err: any) {
      toast.error('Failed to submit: ' + err.message)
    } finally {
      setSubmitting(false)
    }
  }

  /* -- Export to XLSX -- */
  const handleExport = async () => {
    setExporting(true)
    try {
      const params: Record<string, unknown> = {
        draw: 1, start: 0, length: 99999,
        'order[0][column]': 0, 'order[0][dir]': 'desc',
        'search[value]': search,
      }
      if (siteFilter) params.site_code = siteFilter
      if (regionFilter) params.region = regionFilter
      if (criticalFilter) params.is_critical = criticalFilter

      const res = await api.getActivitiesDT(params)
      const rows = res.data || []
      if (rows.length === 0) { toast.warning('No data to export'); return }

      const exportCols = [
        { key: 'id', label: 'ID' },
        { key: 'line_number', label: 'Line #' },
        { key: 'activity_type', label: 'Activity Type' },
        { key: 'sub_activity', label: 'Sub Activity' },
        { key: 'site_name', label: 'Site' },
        { key: 'region', label: 'Region' },
        { key: 'first_owner', label: 'Owner' },
        { key: 'status', label: 'Status' },
        { key: 'is_critical', label: 'Critical' },
      ]

      const header = exportCols.map(c => c.label)
      const data = rows.map((r: any) => exportCols.map(c =>
        c.key === 'is_critical' ? (r[c.key] ? 'Yes' : 'No') : (r[c.key] ?? '')
      ))
      const ws = XLSX.utils.aoa_to_sheet([header, ...data])
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, 'Activities')
      const today = new Date().toISOString().slice(0, 10)
      XLSX.writeFile(wb, `Activities_${today}.xlsx`)
      toast.success(`Exported ${rows.length} records`)
    } catch (err: any) {
      toast.error('Export failed: ' + err.message)
    } finally {
      setExporting(false)
    }
  }

  /* -- Drag/drop for file upload -- */
  const handleDragOver = (e: React.DragEvent) => { e.preventDefault(); e.currentTarget.classList.add('border-violet-400', 'bg-violet-50') }
  const handleDragLeave = (e: React.DragEvent) => { e.currentTarget.classList.remove('border-violet-400', 'bg-violet-50') }
  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault(); e.currentTarget.classList.remove('border-violet-400', 'bg-violet-50')
    const file = e.dataTransfer.files[0]
    if (file) setSupportFile(file)
  }


  /* --------------------------------------------------------------
     RENDER
  -------------------------------------------------------------- */

  return (
    <div>
      {/* -- Filters -- */}
      <div style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '0.75rem', padding: '20px 24px', marginBottom: 20 }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr) auto', gap: 16, alignItems: 'end' }}>
          <div>
            <label style={{ fontSize: '0.75rem', fontWeight: 600, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', display: 'block', marginBottom: 8 }}>Search</label>
            <Input placeholder="Search activities..." value={search} onChange={e => setSearch(e.target.value)} onKeyDown={e => e.key === 'Enter' && handleApplyFilters()} />
          </div>
          <div>
            <label style={{ fontSize: '0.75rem', fontWeight: 600, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', display: 'block', marginBottom: 8 }}>Region</label>
            <Select value={regionFilter} onChange={e => setRegionFilter(e.target.value)}>
              <option value="">All Regions</option>
              {REGIONS.map(r => <option key={r} value={r}>{r}</option>)}
            </Select>
          </div>
          <div>
            <label style={{ fontSize: '0.75rem', fontWeight: 600, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', display: 'block', marginBottom: 8 }}>Critical Only</label>
            <Select value={criticalFilter} onChange={e => setCriticalFilter(e.target.value)}>
              <option value="">All</option>
              <option value="true">Critical Only</option>
              <option value="false">Non-Critical</option>
            </Select>
          </div>
          <div>
            <label style={{ fontSize: '0.75rem', fontWeight: 600, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', display: 'block', marginBottom: 8 }}>Site</label>
            <Input placeholder="Site code..." value={siteFilter} onChange={e => setSiteFilter(e.target.value)} />
          </div>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
            <Button size="sm" onClick={handleApplyFilters} style={{ height: 36, paddingLeft: 14, paddingRight: 14 }}><Filter className="h-3.5 w-3.5 mr-1.5" />Apply</Button>
            <Button size="sm" variant="secondary" onClick={handleReset} title="Reset" style={{ height: 36, width: 36, padding: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}><RotateCcw className="h-3.5 w-3.5" /></Button>
          </div>
        </div>
      </div>

      {/* -- Table Card -- */}
      <div style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '0.75rem', overflow: 'hidden' }}>
        {/* Card header */}
        <div style={{ padding: '16px 24px', borderBottom: '1px solid #f1f5f9', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: '#f8fafc' }}>
          <h3 style={{ fontSize: '0.938rem', fontWeight: 600, color: '#0f172a', margin: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
            <ListChecks size={16} color="#8b5cf6" />
            Activities List
          </h3>
          <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
            {/* Page size */}
            <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
              <span style={{ fontSize: '0.813rem', color: '#64748b' }}>Show</span>
              <select
                value={pageSize}
                onChange={e => handlePageSizeChange(Number(e.target.value))}
                style={{ height: 32, padding: '0 10px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.813rem', color: '#334155', background: '#fff' }}
              >
                {PAGE_SIZES.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
              <span style={{ fontSize: '0.813rem', color: '#64748b' }}>entries</span>
            </div>
            {/* Export */}
            <Button size="sm" variant="success" onClick={handleExport} disabled={exporting} style={{ height: 34, paddingLeft: 12, paddingRight: 14 }}>
              {exporting ? <Loader2 className="h-3.5 w-3.5 animate-spin mr-1.5" /> : <FileSpreadsheet className="h-3.5 w-3.5 mr-1.5" />}
              Export
            </Button>
          </div>
        </div>

        {/* Table */}
        {loading ? (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '40px 0', gap: 8 }}>
            <Loader2 size={20} style={{ animation: 'spin 1s linear infinite', color: '#7c3aed' }} />
            <span style={{ fontSize: '0.813rem', color: '#64748b' }}>Loading activities...</span>
          </div>
        ) : (
          <>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead>
                  <tr>
                    {['ID', 'Line #', 'Activity Type', 'Sub Activity', 'Site', 'Region', 'Owner', 'Status', 'Critical', 'Actions'].map((h, i) => (
                      <th
                        key={h}
                        onClick={() => i < 9 && handleSort(i)}
                        style={{
                          background: '#f8fafc', color: '#475569', fontWeight: 600,
                          fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.04em',
                          padding: '12px 16px', borderBottom: '1px solid #e2e8f0',
                          textAlign: 'left', whiteSpace: 'nowrap',
                          cursor: i < 9 ? 'pointer' : 'default', userSelect: 'none',
                        }}
                      >
                        {h}
                        {i < 9 && sortCol === i && (
                          <span style={{ marginLeft: 4 }}>{sortDir === 'asc' ? '▲' : '▼'}</span>
                        )}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {activities.length === 0 ? (
                    <tr>
                      <td colSpan={10} style={{ padding: 40, textAlign: 'center', color: '#94a3b8' }}>
                        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8 }}>
                          <Inbox size={32} color="#cbd5e1" />
                          <span style={{ fontSize: '0.875rem', fontWeight: 500 }}>No data available</span>
                        </div>
                      </td>
                    </tr>
                  ) : activities.map((a: any, i: number) => (
                    <tr
                      key={a.id}
                      style={{ transition: 'background 0.1s' }}
                      onMouseEnter={e => { e.currentTarget.style.background = '#f8fafc' }}
                      onMouseLeave={e => { e.currentTarget.style.background = 'transparent' }}
                    >
                      <td style={{ padding: '11px 16px', fontSize: '0.875rem', color: '#64748b', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle' }}>{a.id}</td>
                      <td style={{ padding: '11px 16px', fontSize: '0.875rem', fontWeight: 600, color: '#7c3aed', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle' }}>{a.line_number || '-'}</td>
                      <td style={{ padding: '11px 16px', fontSize: '0.875rem', color: '#334155', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle' }}>{a.activity_type || '-'}</td>
                      <td style={{ padding: '11px 16px', fontSize: '0.875rem', color: '#475569', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle', maxWidth: 220, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{truncateText(a.sub_activity, 50)}</td>
                      <td style={{ padding: '11px 16px', fontSize: '0.875rem', color: '#475569', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle' }}>{a.site_name || '-'}</td>
                      <td style={{ padding: '11px 16px', fontSize: '0.875rem', color: '#475569', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle' }}>{a.region || '-'}</td>
                      <td style={{ padding: '11px 16px', fontSize: '0.875rem', color: '#475569', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle' }}>{a.first_owner || '-'}</td>
                      <td style={{ padding: '11px 16px', fontSize: '0.875rem', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle' }}><StatusBadge status={a.status} /></td>
                      <td style={{ padding: '11px 16px', fontSize: '0.875rem', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle' }}><CriticalBadge value={a.is_critical} /></td>
                      <td style={{ padding: '11px 16px', fontSize: '0.875rem', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle' }}>
                        <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
                          <button onClick={() => handleView(a.id)} title="View Details" style={{ width: 30, height: 30, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', borderRadius: 6, border: '1px solid #e2e8f0', background: '#fff', color: '#7c3aed', cursor: 'pointer', transition: 'all 0.15s' }} onMouseEnter={e => { e.currentTarget.style.background = '#f5f3ff'; e.currentTarget.style.borderColor = '#c4b5fd' }} onMouseLeave={e => { e.currentTarget.style.background = '#fff'; e.currentTarget.style.borderColor = '#e2e8f0' }}>
                            <Eye size={14} />
                          </button>
                          <button onClick={() => handleReportOpen(a)} title="Report Issue" style={{ width: 30, height: 30, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', borderRadius: 6, border: '1px solid #e2e8f0', background: '#fff', color: '#f59e0b', cursor: 'pointer', transition: 'all 0.15s' }} onMouseEnter={e => { e.currentTarget.style.background = '#fffbeb'; e.currentTarget.style.borderColor = '#fcd34d' }} onMouseLeave={e => { e.currentTarget.style.background = '#fff'; e.currentTarget.style.borderColor = '#e2e8f0' }}>
                            <Flag size={14} />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination footer */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '14px 20px', borderTop: '1px solid #f1f5f9' }}>
              <span style={{ fontSize: '0.813rem', color: '#64748b' }}>
                {recordsFiltered > 0
                  ? `Showing ${page + 1} to ${Math.min(page + pageSize, recordsFiltered)} of ${recordsFiltered.toLocaleString()} activities`
                  : 'No activities found'}
                {recordsFiltered < recordsTotal && ` (filtered from ${recordsTotal.toLocaleString()} total)`}
              </span>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <button disabled={currentPage <= 1} onClick={() => handlePageChange(page - pageSize)} style={{ width: 32, height: 32, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', borderRadius: 6, border: '1px solid #e2e8f0', background: '#fff', color: currentPage <= 1 ? '#cbd5e1' : '#475569', cursor: currentPage <= 1 ? 'not-allowed' : 'pointer' }}>
                  <ChevronLeft size={16} />
                </button>
                <span style={{ fontSize: '0.813rem', color: '#475569', padding: '0 10px', fontWeight: 500 }}>Page {currentPage} of {totalPages || 1}</span>
                <button disabled={currentPage >= totalPages} onClick={() => handlePageChange(page + pageSize)} style={{ width: 32, height: 32, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', borderRadius: 6, border: '1px solid #e2e8f0', background: '#fff', color: currentPage >= totalPages ? '#cbd5e1' : '#475569', cursor: currentPage >= totalPages ? 'not-allowed' : 'pointer' }}>
                  <ChevronRight size={16} />
                </button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* --------------------------------------------------------------
          VIEW ACTIVITY MODAL (8 sections, 50+ fields)
      -------------------------------------------------------------- */}
      <Dialog open={viewOpen} onOpenChange={setViewOpen}>
        <DialogContent size="xl">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: '1.125rem' }}>
              <Eye size={18} color="#8b5cf6" /> Activity Details
            </DialogTitle>
          </DialogHeader>
          {viewLoading ? (
            <div style={{ display: 'flex', justifyContent: 'center', padding: 48 }}>
              <Loader2 size={28} style={{ animation: 'spin 1s linear infinite', color: '#7c3aed' }} />
            </div>
          ) : viewActivity && (
            <div style={{ maxHeight: '68vh', overflowY: 'auto', padding: '8px 28px 28px' }}>
              {/* Section 1: Activity Identification */}
              <DetailSection title="Activity Identification">
                <DetailGrid>
                  <DetailItem label="ID" value={viewActivity.id} />
                  <DetailItem label="Title" value={viewActivity.title} />
                  <DetailItem label="Line Number" value={viewActivity.line_number} />
                  <DetailItem label="Process (Level 2)" value={viewActivity.activity_type} />
                  <DetailItem label="Sub Process (Level 3)" value={viewActivity.sub_activity} />
                  <DetailItem label="Activity Details (Level 4)" value={viewActivity.activity_description} />
                  <DetailItem label="Activity Type" value={viewActivity.activity_type_category} />
                </DetailGrid>
              </DetailSection>

              {/* Section 2: Location & Site */}
              <DetailSection title="Location & Site">
                <DetailGrid>
                  <DetailItem label="Region" value={viewActivity.region} />
                  <DetailItem label="Activity Location" value={viewActivity.activity_location} />
                  <DetailItem label="Site ID" value={viewActivity.site_code} />
                  <DetailItem label="Site" value={viewActivity.site_name} />
                  <DetailItem label="Segment" value={viewActivity.segment} />
                </DetailGrid>
              </DetailSection>

              {/* Section 3: Classification */}
              <DetailSection title="Classification">
                <DetailGrid>
                  <DetailItem label="Fin Statement Category" value={viewActivity.fin_statement_category} />
                  <DetailItem label="Normalized Activity Name" value={viewActivity.normalized_activity_name} />
                  <DetailItem label="Purpose" value={viewActivity.purpose} />
                  <DetailItem label="System Application" value={viewActivity.system_application} />
                  <DetailItem label="North Star" value={viewActivity.north_star} />
                  <DetailItem label="GFA FSC" value={viewActivity.gfa_fsc} />
                </DetailGrid>
              </DetailSection>

              {/* Section 4: Timing & Frequency */}
              <DetailSection title="Timing & Frequency">
                <DetailGrid>
                  <DetailItem label="Frequency" value={viewActivity.frequency} />
                  <DetailItem label="Work Day KPI" value={viewActivity.workday_kpi} />
                  <DetailItem label="Time KPI" value={viewActivity.time_kpi} />
                  <DetailItem label="Week" value={viewActivity.week} />
                  <DetailItem label="Total Estimated Time (min)" value={viewActivity.total_estimated_time} />
                  <DetailItem label="Est Time (hr per frequency)" value={viewActivity.est_time} />
                </DetailGrid>
              </DetailSection>

              {/* Section 5: Ownership & Personnel */}
              <DetailSection title="Ownership & Personnel">
                <DetailGrid>
                  <DetailItem label="Employee ID" value={viewActivity.employee_id} />
                  <DetailItem label="Activity Current Owner" value={viewActivity.first_owner} />
                  <DetailItem label="Owner Email" value={viewActivity.first_owner_email} />
                  <DetailItem label="CRM ID" value={viewActivity.crm_id} />
                  <DetailItem label="CRM Name" value={viewActivity.crm_name} />
                  <DetailItem label="CRM Email" value={viewActivity.crm_email} />
                  <DetailItem label="Responsible ID" value={viewActivity.responsible_id} />
                  <DetailItem label="Responsible Name" value={viewActivity.responsible_name} />
                  <DetailItem label="Responsible Email" value={viewActivity.responsible_email} />
                  <DetailItem label="Activity Current Team Owner" value={viewActivity.current_team_owner} />
                </DetailGrid>
              </DetailSection>

              {/* Section 6: Status & Scope */}
              <DetailSection title="Status & Scope">
                <DetailGrid>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '6px 0' }}>
                    <span style={{ fontSize: '0.75rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.04em', minWidth: 160 }}>Activity Status</span>
                    <StatusBadge status={viewActivity.status} />
                  </div>
                  <DetailItem label="In Transition Scope" value={viewActivity.in_transition_scope} />
                  <DetailItem label="In Optimization Scope" value={viewActivity.in_optimization_scope} />
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '6px 0' }}>
                    <span style={{ fontSize: '0.75rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.04em', minWidth: 160 }}>In Month End Checklist</span>
                    <CriticalBadge value={viewActivity.is_month_end} />
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '6px 0' }}>
                    <span style={{ fontSize: '0.75rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.04em', minWidth: 160 }}>Is Critical</span>
                    <CriticalBadge value={viewActivity.is_critical} />
                  </div>
                  <DetailItem label="S.No." value={viewActivity.sequential_number} />
                </DetailGrid>
              </DetailSection>

              {/* Section 7: Controls & SOP */}
              <DetailSection title="Controls & SOP">
                <DetailGrid>
                  <DetailItem label="Control ID" value={viewActivity.control_id} />
                  <div style={{ display: 'flex', alignItems: 'baseline', gap: 10, padding: '6px 0' }}>
                    <span style={{ fontSize: '0.75rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.04em', minWidth: 160 }}>SOP Link</span>
                    {viewActivity.sop_link
                      ? <a href={viewActivity.sop_link} target="_blank" rel="noopener noreferrer" style={{ fontSize: '0.875rem', color: '#7c3aed', textDecoration: 'underline' }}>Open SOP</a>
                      : <span style={{ fontSize: '0.875rem', color: '#94a3b8' }}>-</span>
                    }
                  </div>
                  <DetailItem label="SOP Exists" value={viewActivity.sop_exist} />
                </DetailGrid>
              </DetailSection>

              {/* Section 8: Controller & Metadata */}
              <DetailSection title="Controller & Metadata">
                <DetailGrid>
                  <DetailItem label="Controller Name" value={viewActivity.controller_name} />
                  <DetailItem label="Controller Email" value={viewActivity.controller_email} />
                  <DetailItem label="Created By" value={viewActivity.created_by} />
                  <DetailItem label="Created At" value={formatDate(viewActivity.created_at)} />
                  <DetailItem label="Modified By" value={viewActivity.updated_by} />
                  <DetailItem label="Modified At" value={formatDate(viewActivity.updated_at)} />
                </DetailGrid>
              </DetailSection>
            </div>
          )}
          <DialogFooter>
            <Button variant="secondary" onClick={() => setViewOpen(false)}>Close</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* --------------------------------------------------------------
          REPORT ISSUE MODAL
      -------------------------------------------------------------- */}
      <Dialog open={reportOpen} onOpenChange={setReportOpen}>
        <DialogContent size="xl">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: '1.125rem' }}>
              <Flag size={18} color="#f59e0b" /> Report Activity Issue / Request Update
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleReportSubmit}>
            <div style={{ maxHeight: '70vh', overflowY: 'auto', padding: '8px 28px 28px' }}>

              {/* Activity Reference */}
              {reportActivity && (
                <div style={{ marginBottom: 28 }}>
                  <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: '#4338ca', marginBottom: 14, display: 'flex', alignItems: 'center', gap: 8 }}>
                    🔑 Activity Reference
                    <span style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: 400, marginLeft: 4 }}>(Primary Keys for Mapping)</span>
                  </h4>
                  <div style={{ background: 'linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%)', borderRadius: 12, padding: 18, border: '2px solid #818cf8' }}>
                    {/* Activity Name full width */}
                    <div style={{ background: '#fff', borderRadius: 8, padding: 14, marginBottom: 10, borderLeft: '4px solid #4f46e5' }}>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4f46e5', textTransform: 'uppercase', marginBottom: 3 }}>Activity Name</div>
                      <div style={{ fontSize: '1.063rem', fontWeight: 600, color: '#1e293b' }}>{reportActivity.title || reportActivity.activity_type || '-'}</div>
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 8 }}>
                      {[
                        ['Activity ID', reportActivity.id, true],
                        ['Line Number', reportActivity.line_number, true],
                        ['Activity Type', reportActivity.activity_type, false],
                        ['Site Code', reportActivity.site_code, true],
                        ['Site Name', reportActivity.site_name, false],
                        ['Employee ID', reportActivity.employee_id, true],
                        ['Current Owner', reportActivity.first_owner, false],
                        ['Control ID', reportActivity.control_id, true],
                        ['Region / Segment', `${reportActivity.region || '-'} / ${reportActivity.segment || '-'}`, false],
                      ].map(([label, value, mono]) => (
                        <div key={label as string} style={{ background: '#fff', borderRadius: 8, padding: '11px 14px' }}>
                          <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4f46e5', textTransform: 'uppercase', marginBottom: 3 }}>{label as string}</div>
                          <div style={{ fontSize: '0.875rem', color: '#312e81', fontFamily: mono ? 'monospace' : 'inherit', fontWeight: mono ? 700 : 400 }}>{String(value || '-')}</div>
                        </div>
                      ))}
                    </div>
                    <p style={{ fontSize: '0.75rem', color: '#64748b', textAlign: 'center', marginTop: 12 }}>These fields are auto-filled and will be stored with the request for mapping purposes</p>
                  </div>
                </div>
              )}

              {/* Request Type */}
              <div style={{ marginBottom: 28 }}>
                <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: '#4338ca', marginBottom: 14, display: 'flex', alignItems: 'center', gap: 8 }}>
                  📋 What needs to be updated?
                </h4>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 18 }}>
                  <div>
                    <Label style={{ marginBottom: 8, display: 'block', fontSize: '0.813rem' }}>Request Category <span style={{ color: '#f43f5e' }}>*</span></Label>
                    <Select value={issueCategory} onChange={e => setIssueCategory(e.target.value)} required>
                      <option value="">Select category...</option>
                      {ISSUE_CATEGORIES.map(c => <option key={c.value} value={c.value}>{c.label}</option>)}
                    </Select>
                  </div>
                  <div>
                    <Label style={{ marginBottom: 8, display: 'block', fontSize: '0.813rem' }}>Priority <span style={{ color: '#f43f5e' }}>*</span></Label>
                    <Select value={issuePriority} onChange={e => setIssuePriority(e.target.value)}>
                      {['Normal', 'High', 'Urgent', 'Low'].map(p => <option key={p} value={p}>{p}</option>)}
                    </Select>
                  </div>
                </div>
              </div>

              {/* Fields to Update */}
              <div style={{ marginBottom: 28 }}>
                <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: '#4338ca', marginBottom: 10, display: 'flex', alignItems: 'center', gap: 8 }}>
                  ✏️ Select Fields Requiring Update
                </h4>
                <p style={{ fontSize: '0.813rem', color: '#64748b', marginBottom: 12 }}>Check one or more fields (each selected field will show Current & Expected values)</p>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, padding: 14, background: '#f8fafc', borderRadius: 10, border: '1px solid #e2e8f0', marginBottom: 14 }}>
                  {UPDATABLE_FIELDS.map(({ key, label }) => (
                    <label key={key} style={{ display: 'flex', alignItems: 'center', gap: 7, cursor: 'pointer', background: '#fff', padding: '7px 12px', borderRadius: 6, border: `1px solid ${selectedFields.includes(key) ? '#8b5cf6' : '#e2e8f0'}`, fontSize: '0.813rem', transition: 'all 0.15s', color: selectedFields.includes(key) ? '#6d28d9' : '#475569', fontWeight: selectedFields.includes(key) ? 600 : 400 }}>
                      <input type="checkbox" checked={selectedFields.includes(key)} onChange={() => toggleField(key)} style={{ accentColor: '#7c3aed', width: 15, height: 15 }} />
                      {label}
                    </label>
                  ))}
                </div>

                {/* Per-field update cards */}
                {selectedFields.length === 0 ? (
                  <p style={{ textAlign: 'center', fontSize: '0.813rem', color: '#94a3b8', padding: '24px 0' }}>Select fields above to specify current and expected values</p>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                    {selectedFields.map(key => {
                      const field = UPDATABLE_FIELDS.find(f => f.key === key)!
                      const hasOptions = FIELD_OPTIONS[key]
                      return (
                        <div key={key} style={{ borderRadius: 10, border: '1px solid #c4b5fd', background: '#faf5ff', padding: 16 }}>
                          <div style={{ fontSize: '0.813rem', fontWeight: 600, color: '#6d28d9', marginBottom: 10, display: 'flex', alignItems: 'center', gap: 6 }}>
                            ✏️ {field.label}
                          </div>
                          <div style={{ display: 'grid', gridTemplateColumns: '1fr 28px 1fr', gap: 10, alignItems: 'center' }}>
                            <div>
                              <span style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', display: 'block', marginBottom: 5 }}>Current Value</span>
                              <input
                                type="text"
                                readOnly
                                value={fieldValues[key]?.current || ''}
                                style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.875rem', background: '#f1f5f9', color: '#475569' }}
                              />
                            </div>
                            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#94a3b8' }}>
                              <ArrowRight size={16} />
                            </div>
                            <div>
                              <span style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', display: 'block', marginBottom: 5 }}>Expected / Correct Value</span>
                              {hasOptions ? (
                                <select
                                  value={fieldValues[key]?.expected || ''}
                                  onChange={e => updateFieldValue(key, 'expected', e.target.value)}
                                  style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.875rem', background: '#fff', color: '#0f172a' }}
                                >
                                  <option value="">Select...</option>
                                  {hasOptions.map(o => <option key={o} value={o}>{o}</option>)}
                                </select>
                              ) : (
                                <input
                                  type="text"
                                  placeholder="Enter expected value..."
                                  value={fieldValues[key]?.expected || ''}
                                  onChange={e => updateFieldValue(key, 'expected', e.target.value)}
                                  style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.875rem', background: '#fff', color: '#0f172a' }}
                                />
                              )}
                            </div>
                          </div>
                        </div>
                      )
                    })}
                  </div>
                )}
              </div>

              {/* Description */}
              <div style={{ marginBottom: 28 }}>
                <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: '#4338ca', marginBottom: 10, display: 'flex', alignItems: 'center', gap: 8 }}>
                  💬 Details
                </h4>
                <Label style={{ marginBottom: 8, display: 'block', fontSize: '0.813rem' }}>Detailed Description / Reason <span style={{ color: '#f43f5e' }}>*</span></Label>
                <Textarea
                  rows={4}
                  placeholder="Explain the issue in detail, why this change is needed..."
                  value={issueDescription}
                  onChange={e => setIssueDescription(e.target.value)}
                  required
                  style={{ fontSize: '0.875rem' }}
                />
              </div>

              {/* File Upload */}
              <div>
                <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: '#4338ca', marginBottom: 10, display: 'flex', alignItems: 'center', gap: 8 }}>
                  📎 Supporting Information (Optional)
                </h4>
                <div
                  onDragOver={handleDragOver}
                  onDragLeave={handleDragLeave}
                  onDrop={handleDrop}
                  onClick={() => fileInputRef.current?.click()}
                  style={{
                    border: '2px dashed #e2e8f0', borderRadius: 10, padding: 28,
                    textAlign: 'center', cursor: 'pointer', transition: 'all 0.15s',
                  }}
                >
                  <Download size={24} color="#94a3b8" style={{ margin: '0 auto 10px' }} />
                  <p style={{ fontSize: '0.875rem', color: '#475569' }}><strong>Click or drag file here</strong></p>
                  <p style={{ fontSize: '0.813rem', color: '#94a3b8', marginTop: 6 }}>Accepted: CSV, XLSX, PNG, JPG, PDF (max 5MB)</p>
                  {supportFile && (
                    <p style={{ fontSize: '0.813rem', color: '#7c3aed', fontWeight: 500, marginTop: 10 }}>
                      {supportFile.name} ({Math.round(supportFile.size / 1024)} KB)
                    </p>
                  )}
                  <input ref={fileInputRef} type="file" style={{ display: 'none' }} accept=".csv,.xlsx,.xls,.png,.jpg,.jpeg,.pdf" onChange={e => setSupportFile(e.target.files?.[0] || null)} />
                </div>
              </div>

            </div>
            <DialogFooter>
              <Button type="button" variant="secondary" onClick={() => setReportOpen(false)}>Cancel</Button>
              <Button type="submit" disabled={submitting}>
                {submitting && <Loader2 size={14} style={{ animation: 'spin 1s linear infinite', marginRight: 4 }} />}
                Submit Request
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
    </div>
  )
}

/* --------------------------------------------------------------
   HELPER COMPONENTS
-------------------------------------------------------------- */

function DetailSection({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div style={{ marginBottom: 24 }}>
      <h5 style={{ fontSize: '0.813rem', fontWeight: 700, color: '#6d28d9', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 12, paddingBottom: 8, borderBottom: '2px solid #ede9fe' }}>
        {title}
      </h5>
      {children}
    </div>
  )
}

function DetailGrid({ children }: { children: React.ReactNode }) {
  return <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px 32px' }}>{children}</div>
}

function DetailItem({ label, value }: { label: string; value: any }) {
  return (
    <div style={{ display: 'flex', alignItems: 'baseline', gap: 10, padding: '6px 0' }}>
      <span style={{ fontSize: '0.75rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.04em', minWidth: 160, flexShrink: 0 }}>{label}</span>
      <span style={{ fontSize: '0.875rem', color: '#1e293b' }}>{value ?? '-'}</span>
    </div>
  )
}

function formatDate(dateStr: string | null | undefined): string {
  if (!dateStr) return '-'
  try {
    const d = new Date(dateStr)
    return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
  } catch { return dateStr }
}
