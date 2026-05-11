import { useEffect, useState, useCallback } from 'react'
import { api } from '@/lib/api'
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter,
} from '@/components/ui/dialog'
import { Textarea } from '@/components/ui/textarea'
import {
  Loader2, ChevronLeft, ChevronRight, Eye, Edit, Plus, Filter,
  RotateCcw, FileSpreadsheet, AlertCircle, Send, Save, Info, Link, Users,
} from 'lucide-react'
import { toast } from 'sonner'
import * as XLSX from 'xlsx'

/* ══════════════════════════════════════════════════════════════
   BADGE COMPONENTS  (inline styles — className won't render)
══════════════════════════════════════════════════════════════ */

function StatusBadge({ status }: { status: string | null }) {
  const s = status || 'Open'
  const styles: Record<string, { bg: string; color: string; border: string }> = {
    'Open': { bg: '#fef2f2', color: '#991b1b', border: '#fecaca' },
    'In Progress': { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
    'Completed': { bg: '#ecfdf5', color: '#065f46', border: '#6ee7b7' },
  }
  const c = styles[s] || styles['Open']
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', padding: '3px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: c.bg, color: c.color, border: `1px solid ${c.border}` }}>
      {s}
    </span>
  )
}

function SeverityBadge({ severity }: { severity: string | null }) {
  const s = severity || 'Low'
  const c = s === 'High'
    ? { bg: '#fef2f2', color: '#991b1b', border: '#fecaca' }
    : { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' }
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', padding: '3px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: c.bg, color: c.color, border: `1px solid ${c.border}` }}>
      {s}
    </span>
  )
}

function truncateText(text: string | null, max: number) {
  if (!text) return '-'
  return text.length > max ? text.slice(0, max) + '...' : text
}

function formatDate(date: string | null) {
  if (!date) return '-'
  try { return new Date(date).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' }) }
  catch { return date }
}

/* ══════════════════════════════════════════════════════════════
   SHARED STYLES
══════════════════════════════════════════════════════════════ */
const labelStyle: React.CSSProperties = { display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 6 }
const selectStyle: React.CSSProperties = { width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }
const inputStyle: React.CSSProperties = { width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }
const thStyle: React.CSSProperties = { background: '#f8fafc', color: '#475569', fontWeight: 600, fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.04em', padding: '12px 14px', borderBottom: '1px solid #e2e8f0', textAlign: 'left', whiteSpace: 'nowrap' }
const tdStyle: React.CSSProperties = { padding: '11px 14px', fontSize: '0.813rem', color: '#334155', borderBottom: '1px solid #f1f5f9' }

/* ══════════════════════════════════════════════════════════════
   ISSUE TYPES (used in filter + create form)
══════════════════════════════════════════════════════════════ */
const ISSUE_TYPES = [
  'Activity Deferred',
  'Activity No Longer Needed',
  'Activity Not Performed to Expectation',
  'Activity Reassignment',
  'Duplicate',
  'Prioritization (Level Load) issue',
  'Resource Availability',
  'SOP/Process Issues',
]

/* ══════════════════════════════════════════════════════════════
   MAIN COMPONENT
══════════════════════════════════════════════════════════════ */

export default function IssuesPage() {
  // ── Data state ──
  const [items, setItems] = useState<any[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(25)
  const [loading, setLoading] = useState(false)

  // ── Filter state (dropdown = visible; applied = used in API call) ──
  const [statusFilter, setStatusFilter] = useState('')
  const [severityFilter, setSeverityFilter] = useState('')
  const [typeFilter, setTypeFilter] = useState('')
  const [appliedFilters, setAppliedFilters] = useState({ status: '', severity: '', issue_type: '' })

  // ── Dropdown data (employees, sites, projects) ──
  const [employees, setEmployees] = useState<any[]>([])
  const [sites, setSites] = useState<any[]>([])
  const [projects, setProjects] = useState<any[]>([])

  // ── View modal ──
  const [viewOpen, setViewOpen] = useState(false)
  const [viewItem, setViewItem] = useState<any>(null)
  const [viewLoading, setViewLoading] = useState(false)

  // ── Edit modal ──
  const [editOpen, setEditOpen] = useState(false)
  const [editItem, setEditItem] = useState<any>(null)
  const [editForm, setEditForm] = useState<any>({})
  const [editSaving, setEditSaving] = useState(false)

  // ── Create modal ──
  const [createOpen, setCreateOpen] = useState(false)
  const [createForm, setCreateForm] = useState<any>({})
  const [createSaving, setCreateSaving] = useState(false)

  // ── Export ──
  const [exporting, setExporting] = useState(false)

  /* ══════════════════════════════════════════════════════════════
     LOAD ISSUES (paginated, with applied filters)
  ══════════════════════════════════════════════════════════════ */
  const loadIssues = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, unknown> = {
        page,
        page_size: pageSize,
        ...(appliedFilters.status && { status: appliedFilters.status }),
        ...(appliedFilters.severity && { severity: appliedFilters.severity }),
        ...(appliedFilters.issue_type && { issue_type: appliedFilters.issue_type }),
      }
      const res = await api.getIssues(params)
      const d = res?.data || res
      setItems(d.items || [])
      setTotal(d.total || 0)
    } catch (err: any) {
      console.error('Load issues error:', err)
      toast.error('Failed to load issues: ' + (err?.message || 'Unknown error'))
    } finally { setLoading(false) }
  }, [page, pageSize, appliedFilters])

  useEffect(() => { loadIssues() }, [loadIssues])

  /* ══════════════════════════════════════════════════════════════
     LOAD DROPDOWN DATA (employees, sites, projects)
  ══════════════════════════════════════════════════════════════ */
  useEffect(() => {
    const loadDropdowns = async () => {
      try {
        const [empRes, siteRes, projRes] = await Promise.all([
          api.getEmployees({ page_size: 500 }),
          api.getSites({ page_size: 200 }),
          api.getProjects({ page_size: 500 }),
        ])
        setEmployees(empRes?.data?.items || [])
        setSites(siteRes?.data?.items || [])
        // projects endpoint returns data as array or data.items
        const projData = projRes?.data
        setProjects(Array.isArray(projData) ? projData : projData?.items || [])
      } catch (err) { console.error('Failed to load dropdowns:', err) }
    }
    loadDropdowns()
  }, [])

  /* ── Filter handlers ── */
  const applyFilters = () => {
    setAppliedFilters({ status: statusFilter, severity: severityFilter, issue_type: typeFilter })
    setPage(1)
  }
  const resetFilters = () => {
    setStatusFilter(''); setSeverityFilter(''); setTypeFilter('')
    setAppliedFilters({ status: '', severity: '', issue_type: '' })
    setPage(1)
  }

  /* ── View Issue ── */
  const handleView = async (id: number) => {
    setViewLoading(true)
    setViewOpen(true)
    try {
      const res = await api.getIssue(id)
      setViewItem(res?.data || res)
    } catch (err: any) {
      toast.error('Failed to load issue: ' + err.message)
      setViewOpen(false)
    } finally { setViewLoading(false) }
  }

  /* ── Open Edit Modal ── */
  const handleOpenEdit = async (id: number) => {
    try {
      const res = await api.getIssue(id)
      const issue = res?.data || res
      setEditItem(issue)
      setEditForm({
        status: issue.status || 'Open',
        resolution_owner_id: issue.resolution_owner_id || '',
        pm_tm_comments: issue.pm_tm_comments || '',
        resolution_owner_comments: issue.resolution_owner_comments || '',
      })
      setEditOpen(true)
    } catch (err: any) {
      toast.error('Failed to load issue: ' + err.message)
    }
  }

  /* ── Save Edit ── */
  const handleSaveEdit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!editItem) return
    setEditSaving(true)
    try {
      const payload: any = { ...editForm }
      // Resolve owner name from employee list
      if (payload.resolution_owner_id) {
        const emp = employees.find((e: any) => e.id === Number(payload.resolution_owner_id))
        payload.resolution_owner = emp?.employee_name || ''
        payload.resolution_owner_id = Number(payload.resolution_owner_id)
      } else {
        payload.resolution_owner = null
        payload.resolution_owner_id = null
      }
      await api.updateIssue(editItem.id, payload)
      toast.success('Issue updated successfully!')
      setEditOpen(false)
      setEditItem(null)
      loadIssues()
    } catch (err: any) {
      toast.error('Failed to update issue: ' + err.message)
    } finally { setEditSaving(false) }
  }

  /* ── Create Issue ── */
  const handleCreateIssue = async (e: React.FormEvent) => {
    e.preventDefault()
    setCreateSaving(true)
    try {
      const payload: any = { ...createForm }
      // Resolve names from IDs
      if (payload.trainer_id) {
        const emp = employees.find((e: any) => e.id === Number(payload.trainer_id))
        payload.trainer_name = emp?.employee_name || ''
        payload.trainer_id = Number(payload.trainer_id)
      }
      if (payload.trainee_id) {
        const emp = employees.find((e: any) => e.id === Number(payload.trainee_id))
        payload.trainee_name = emp?.employee_name || ''
        payload.trainee_id = Number(payload.trainee_id)
      }
      if (payload.resolution_owner_id) {
        const emp = employees.find((e: any) => e.id === Number(payload.resolution_owner_id))
        payload.resolution_owner = emp?.employee_name || ''
        payload.resolution_owner_id = Number(payload.resolution_owner_id)
      }
      const res = await api.createIssue(payload)
      const d = res?.data || res
      toast.success(`Issue ${d.issue_number || ''} created successfully!`)
      setCreateOpen(false)
      setCreateForm({})
      loadIssues()
    } catch (err: any) {
      toast.error('Failed to create issue: ' + err.message)
    } finally { setCreateSaving(false) }
  }

  /* ── Export to Excel ── */
  const handleExport = async () => {
    setExporting(true)
    try {
      const params: Record<string, unknown> = {
        page: 1, page_size: 99999,
        ...(appliedFilters.status && { status: appliedFilters.status }),
        ...(appliedFilters.severity && { severity: appliedFilters.severity }),
        ...(appliedFilters.issue_type && { issue_type: appliedFilters.issue_type }),
      }
      const res = await api.getIssues(params)
      const allItems = res?.data?.items || []
      if (!allItems.length) { toast.warning('No data to export'); return }
      const exportData = allItems.map((r: any) => ({
        'Issue #': r.issue_number || '',
        'Issue Type': r.issue_type || '',
        'Severity': r.severity || '',
        'Activity Phase': r.activity_phase || '',
        'Status': r.status || '',
        'Site': r.site || '',
        'Region': r.region || '',
        'Project': r.project_name || '',
        'Trainer': r.trainer_name || '',
        'Trainee': r.trainee_name || '',
        'Reported By': r.requestor || '',
        'Description': r.issue_description || '',
        'Created At': r.created_at ? new Date(r.created_at).toLocaleDateString() : '',
      }))
      const ws = XLSX.utils.json_to_sheet(exportData)
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, 'WT_Issues')
      XLSX.writeFile(wb, `WT_Issues_${new Date().toISOString().slice(0, 10)}.xlsx`)
      toast.success(`Exported ${allItems.length} records`)
    } catch (err: any) {
      toast.error('Export failed: ' + err.message)
    } finally { setExporting(false) }
  }

  const totalPages = Math.ceil(total / pageSize)

  // ── PLACEHOLDER RENDER (will be replaced in Parts 3-9) ──
  return (
    <div>
      {/* ── Filters Panel ── */}
      <div style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: 10, padding: '16px 20px', marginBottom: 16 }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr) auto', gap: 16, alignItems: 'end' }}>
          <div>
            <label style={labelStyle}>Status</label>
            <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)} style={selectStyle}>
              <option value="">All Status</option>
              <option value="Open">Open</option>
              <option value="In Progress">In Progress</option>
              <option value="Completed">Completed</option>
            </select>
          </div>
          <div>
            <label style={labelStyle}>Severity</label>
            <select value={severityFilter} onChange={e => setSeverityFilter(e.target.value)} style={selectStyle}>
              <option value="">All Severity</option>
              <option value="High">High</option>
              <option value="Low">Low</option>
            </select>
          </div>
          <div>
            <label style={labelStyle}>Issue Type</label>
            <select value={typeFilter} onChange={e => setTypeFilter(e.target.value)} style={selectStyle}>
              <option value="">All Types</option>
              {ISSUE_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div style={{ display: 'flex', gap: 8 }}>
            <button onClick={applyFilters}
              style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '8px 16px', borderRadius: 8, background: '#7c3aed', color: '#fff', border: 'none', cursor: 'pointer', fontSize: '0.813rem', fontWeight: 500 }}>
              <Filter size={13} /> Apply
            </button>
            <button onClick={resetFilters}
              style={{ display: 'inline-flex', alignItems: 'center', justifyContent: 'center', width: 36, height: 36, borderRadius: 8, background: '#f1f5f9', color: '#475569', border: '1px solid #e2e8f0', cursor: 'pointer' }}>
              <RotateCcw size={13} />
            </button>
          </div>
        </div>
      </div>

      {/* ── Data Table Card ── */}
      <div style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '0.75rem', overflow: 'hidden' }}>
        {/* Card Header */}
        <div style={{ padding: '14px 24px', borderBottom: '1px solid #f1f5f9', background: '#f8fafc', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <h3 style={{ fontSize: '0.938rem', fontWeight: 600, color: '#0f172a', margin: 0 }}>Issues List</h3>
          <div style={{ display: 'flex', gap: 8 }}>
            <select value={pageSize} onChange={e => { setPageSize(Number(e.target.value)); setPage(1) }}
              style={{ height: 32, padding: '0 10px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.813rem', color: '#334155', background: '#fff' }}>
              {[10, 25, 50, 100].map(s => <option key={s} value={s}>{s}</option>)}
            </select>
            <button onClick={() => setCreateOpen(true)}
              style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 14px', borderRadius: 8, background: '#7c3aed', color: '#fff', border: 'none', cursor: 'pointer', fontSize: '0.813rem', fontWeight: 500 }}>
              <Plus size={13} /> Create Issue
            </button>
            <button onClick={handleExport} disabled={exporting}
              style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 14px', borderRadius: 8, background: '#22c55e', color: '#fff', border: 'none', cursor: 'pointer', fontSize: '0.813rem', fontWeight: 500, opacity: exporting ? 0.7 : 1 }}>
              {exporting ? <Loader2 size={13} style={{ animation: 'spin 1s linear infinite' }} /> : <FileSpreadsheet size={13} />}
              Export
            </button>
          </div>
        </div>

        {/* Table */}
        {loading ? (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '48px 0', gap: 8 }}>
            <Loader2 size={22} style={{ animation: 'spin 1s linear infinite', color: '#7c3aed' }} />
            <span style={{ fontSize: '0.875rem', color: '#64748b' }}>Loading issues...</span>
          </div>
        ) : (
          <>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead>
                  <tr>
                    {['Issue #', 'Activity Details', 'Project', 'Site', 'Issue Type', 'Severity', 'Status', 'Resolution Owner', 'Created', 'Actions'].map(h => (
                      <th key={h} style={thStyle}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {items.length === 0 ? (
                    <tr>
                      <td colSpan={10} style={{ padding: 48, textAlign: 'center', color: '#94a3b8', fontSize: '0.875rem' }}>No issues found</td>
                    </tr>
                  ) : items.map((item: any) => (
                    <tr key={item.id} style={{ transition: 'background 0.1s' }}
                      onMouseEnter={e => e.currentTarget.style.background = '#f8fafc'}
                      onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                      <td style={{ ...tdStyle, fontSize: '0.75rem', color: '#64748b', fontFamily: 'monospace' }}>{item.issue_number || item.id}</td>
                      <td style={{ ...tdStyle, maxWidth: 200 }}>{truncateText(item.activity_details, 40)}</td>
                      <td style={{ ...tdStyle, maxWidth: 150 }}>{truncateText(item.project_name, 25)}</td>
                      <td style={tdStyle}>{item.site || '-'}</td>
                      <td style={{ ...tdStyle, maxWidth: 160 }}>{truncateText(item.issue_type, 25)}</td>
                      <td style={tdStyle}><SeverityBadge severity={item.severity} /></td>
                      <td style={tdStyle}><StatusBadge status={item.status} /></td>
                      <td style={tdStyle}>
                        {item.resolution_owner
                          ? truncateText(item.resolution_owner, 20)
                          : <span style={{ display: 'inline-flex', alignItems: 'center', padding: '3px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: '#fffbeb', color: '#92400e', border: '1px solid #fcd34d' }}>Unassigned</span>
                        }
                      </td>
                      <td style={{ ...tdStyle, fontSize: '0.75rem', color: '#94a3b8' }}>{formatDate(item.created_at)}</td>
                      <td style={tdStyle}>
                        <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
                          <button onClick={() => handleView(item.id)} title="View Details" 
                            style={{ width: 30, height: 30, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', borderRadius: 6, border: '1px solid #e2e8f0', background: '#fff', color: '#7c3aed', cursor: 'pointer', transition: 'all 0.15s' }} 
                            onMouseEnter={e => { e.currentTarget.style.background = '#f5f3ff'; e.currentTarget.style.borderColor = '#c4b5fd' }} 
                            onMouseLeave={e => { e.currentTarget.style.background = '#fff'; e.currentTarget.style.borderColor = '#e2e8f0' }}>
                            <Eye size={14} />
                          </button>
                          <button onClick={() => handleOpenEdit(item.id)} title="Edit Issue" 
                            style={{ width: 30, height: 30, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', borderRadius: 6, border: '1px solid #e2e8f0', background: '#fff', color: '#f59e0b', cursor: 'pointer', transition: 'all 0.15s' }} 
                            onMouseEnter={e => { e.currentTarget.style.background = '#fffbeb'; e.currentTarget.style.borderColor = '#fcd34d' }} 
                            onMouseLeave={e => { e.currentTarget.style.background = '#fff'; e.currentTarget.style.borderColor = '#e2e8f0' }}>
                            <Edit size={14} />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '14px 20px', borderTop: '1px solid #f1f5f9' }}>
              <span style={{ fontSize: '0.813rem', color: '#64748b' }}>
                {total > 0 ? `Showing ${(page - 1) * pageSize + 1} to ${Math.min(page * pageSize, total)} of ${total.toLocaleString()} issues` : 'No issues found'}
              </span>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <button disabled={page <= 1} onClick={() => setPage(p => p - 1)}
                  style={{ width: 32, height: 32, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', borderRadius: 6, border: '1px solid #e2e8f0', background: '#fff', color: page <= 1 ? '#cbd5e1' : '#475569', cursor: page <= 1 ? 'not-allowed' : 'pointer' }}>
                  <ChevronLeft size={16} />
                </button>
                <span style={{ fontSize: '0.813rem', color: '#475569', padding: '0 10px', fontWeight: 500 }}>Page {page} of {totalPages || 1}</span>
                <button disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}
                  style={{ width: 32, height: 32, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', borderRadius: 6, border: '1px solid #e2e8f0', background: '#fff', color: page >= totalPages ? '#cbd5e1' : '#475569', cursor: page >= totalPages ? 'not-allowed' : 'pointer' }}>
                  <ChevronRight size={16} />
                </button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* ══════════════════════════════════════════════════════════
          VIEW ISSUE MODAL
      ══════════════════════════════════════════════════════════ */}
      <Dialog open={viewOpen} onOpenChange={open => { if (!open) { setViewOpen(false); setViewItem(null) } }}>
        <DialogContent size="lg">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <AlertCircle size={18} color="#7c3aed" />
              Issue Details
            </DialogTitle>
          </DialogHeader>
          {viewLoading ? (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 48, gap: 10 }}>
              <Loader2 size={22} style={{ animation: 'spin 1s linear infinite', color: '#7c3aed' }} />
              <span style={{ fontSize: '0.875rem', color: '#64748b' }}>Loading...</span>
            </div>
          ) : viewItem ? (
            <div style={{ padding: '0 24px 20px', maxHeight: '72vh', overflowY: 'auto' }}>
              {/* Row 1: Issue Number, Status */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '14px 24px' }}>
                <div>
                  <div style={labelStyle}>Issue Number</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a', fontWeight: 600 }}>{viewItem.issue_number || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Status</div>
                  <StatusBadge status={viewItem.status} />
                </div>
                <div>
                  <div style={labelStyle}>Issue Type</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.issue_type || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Severity</div>
                  <SeverityBadge severity={viewItem.severity} />
                </div>
                <div>
                  <div style={labelStyle}>Activity Phase</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.activity_phase || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Created</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{formatDate(viewItem.created_at)}</div>
                </div>
              </div>

              <div style={{ height: 1, background: '#e2e8f0', margin: '16px 0' }} />

              {/* Row 2: Activity context */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '14px 24px' }}>
                <div style={{ gridColumn: '1 / -1' }}>
                  <div style={labelStyle}>Activity Details</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.activity_details || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Project</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.project_name || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Site</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.site || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Segment</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.segment || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Region</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.region || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Requestor</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.requestor || viewItem.reported_by || '-'}</div>
                </div>
              </div>

              <div style={{ height: 1, background: '#e2e8f0', margin: '16px 0' }} />

              {/* Row 3: People */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '14px 24px' }}>
                <div>
                  <div style={labelStyle}>Trainer</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.trainer_name || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Trainee</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.trainee_name || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Project Manager</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.project_manager_name || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Transition Manager</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{viewItem.transition_manager_name || '-'}</div>
                </div>
                <div>
                  <div style={labelStyle}>Resolution Owner</div>
                  <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>
                    {viewItem.resolution_owner || <span style={{ display: 'inline-flex', alignItems: 'center', padding: '3px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: '#fffbeb', color: '#92400e', border: '1px solid #fcd34d' }}>Unassigned</span>}
                  </div>
                </div>
              </div>

              <div style={{ height: 1, background: '#e2e8f0', margin: '16px 0' }} />

              {/* Issue Description */}
              <div>
                <div style={labelStyle}>Issue Description</div>
                <p style={{ marginTop: 6, color: '#334155', fontSize: '0.875rem', lineHeight: 1.6, whiteSpace: 'pre-wrap' }}>{viewItem.issue_description || '-'}</p>
              </div>

              {/* PM/TM Comments */}
              {viewItem.pm_tm_comments && (
                <div style={{ marginTop: 14 }}>
                  <div style={labelStyle}>PM/TM Comments</div>
                  <p style={{ marginTop: 6, color: '#334155', fontSize: '0.875rem', lineHeight: 1.6, whiteSpace: 'pre-wrap' }}>{viewItem.pm_tm_comments}</p>
                </div>
              )}

              {/* Resolution Owner Comments */}
              {viewItem.resolution_owner_comments && (
                <div style={{ marginTop: 14 }}>
                  <div style={labelStyle}>Resolution Owner Comments</div>
                  <p style={{ marginTop: 6, color: '#334155', fontSize: '0.875rem', lineHeight: 1.6, whiteSpace: 'pre-wrap' }}>{viewItem.resolution_owner_comments}</p>
                </div>
              )}
            </div>
          ) : null}
          <DialogFooter>
            <button onClick={() => { setViewOpen(false); setViewItem(null) }}
              style={{ padding: '8px 20px', borderRadius: 8, background: '#f1f5f9', color: '#475569', border: '1px solid #e2e8f0', cursor: 'pointer', fontSize: '0.875rem', fontWeight: 500 }}>
              Close
            </button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* ══════════════════════════════════════════════════════════
          EDIT ISSUE MODAL (Status, Resolution Owner, Comments)
      ══════════════════════════════════════════════════════════ */}
      <Dialog open={editOpen} onOpenChange={open => { if (!open) { setEditOpen(false); setEditItem(null) } }}>
        <DialogContent size="md">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <Edit size={18} color="#f59e0b" />
              Manage Issue
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSaveEdit}>
            <div style={{ padding: '0 24px 20px' }}>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 16 }}>
                <div>
                  <label style={labelStyle}>Status</label>
                  <select value={editForm.status || 'Open'} onChange={e => setEditForm({ ...editForm, status: e.target.value })} style={selectStyle}>
                    <option value="Open">Open</option>
                    <option value="In Progress">In Progress</option>
                    <option value="Completed">Completed</option>
                  </select>
                </div>
                <div>
                  <label style={labelStyle}>Resolution Owner</label>
                  <select value={editForm.resolution_owner_id || ''} onChange={e => setEditForm({ ...editForm, resolution_owner_id: e.target.value })} style={selectStyle}>
                    <option value="">Unassigned</option>
                    {employees.map((emp: any) => (
                      <option key={emp.id} value={emp.id}>{emp.employee_name || `${emp.first_name || ''} ${emp.last_name || ''}`.trim()}</option>
                    ))}
                  </select>
                </div>
                <div style={{ gridColumn: '1 / -1' }}>
                  <label style={labelStyle}>PM/TM Comments</label>
                  <Textarea rows={2} placeholder="Comments from Project/Transition Manager..."
                    value={editForm.pm_tm_comments || ''} onChange={e => setEditForm({ ...editForm, pm_tm_comments: e.target.value })}
                    style={{ width: '100%', minHeight: 60, padding: '10px 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff', fontFamily: 'inherit', resize: 'vertical' }} />
                </div>
                <div style={{ gridColumn: '1 / -1' }}>
                  <label style={labelStyle}>Resolution Owner Comments</label>
                  <Textarea rows={2} placeholder="Comments from Resolution Owner..."
                    value={editForm.resolution_owner_comments || ''} onChange={e => setEditForm({ ...editForm, resolution_owner_comments: e.target.value })}
                    style={{ width: '100%', minHeight: 60, padding: '10px 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff', fontFamily: 'inherit', resize: 'vertical' }} />
                </div>
              </div>
            </div>
            <DialogFooter>
              <button type="button" onClick={() => { setEditOpen(false); setEditItem(null) }}
                style={{ padding: '8px 20px', borderRadius: 8, background: '#f1f5f9', color: '#475569', border: '1px solid #e2e8f0', cursor: 'pointer', fontSize: '0.875rem', fontWeight: 500 }}>
                Cancel
              </button>
              <button type="submit" disabled={editSaving}
                style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '8px 20px', borderRadius: 8, background: '#7c3aed', color: '#fff', border: 'none', cursor: editSaving ? 'not-allowed' : 'pointer', fontSize: '0.875rem', fontWeight: 500, opacity: editSaving ? 0.7 : 1 }}>
                {editSaving ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Save size={14} />}
                Save Changes
              </button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* ══════════════════════════════════════════════════════════
          CREATE ISSUE MODAL (3-section form)
      ══════════════════════════════════════════════════════════ */}
      <Dialog open={createOpen} onOpenChange={open => { if (!open) { setCreateOpen(false); setCreateForm({}) } }}>
        <DialogContent size="xl">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <Plus size={18} color="#7c3aed" />
              Report New Issue
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleCreateIssue}>
            <div style={{ padding: '0 24px 20px', maxHeight: '72vh', overflowY: 'auto' }}>

              {/* Section 1: Issue Information */}
              <h4 style={{ margin: '0 0 16px', color: '#7c3aed', fontSize: '0.875rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: 8 }}>
                <Info size={15} /> Issue Information
              </h4>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 16 }}>
                <div>
                  <label style={labelStyle}>Issue Type <span style={{ color: '#ef4444' }}>*</span></label>
                  <select required value={createForm.issue_type || ''} onChange={e => setCreateForm({ ...createForm, issue_type: e.target.value })} style={selectStyle}>
                    <option value="">Select Issue Type</option>
                    {ISSUE_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>
                <div>
                  <label style={labelStyle}>Activity Phase</label>
                  <select value={createForm.activity_phase || ''} onChange={e => setCreateForm({ ...createForm, activity_phase: e.target.value })} style={selectStyle}>
                    <option value="">Select Phase</option>
                    <option value="Guided">Guided</option>
                    <option value="SOP Hand Off/Observation">SOP Hand Off/Observation</option>
                  </select>
                </div>
                <div>
                  <label style={labelStyle}>Severity <span style={{ color: '#ef4444' }}>*</span></label>
                  <select required value={createForm.severity || ''} onChange={e => setCreateForm({ ...createForm, severity: e.target.value })} style={selectStyle}>
                    <option value="">Select Severity</option>
                    <option value="High">High</option>
                    <option value="Low">Low</option>
                  </select>
                </div>
                <div>
                  <label style={labelStyle}>Site</label>
                  <select value={createForm.site || ''} onChange={e => setCreateForm({ ...createForm, site: e.target.value })} style={selectStyle}>
                    <option value="">Select Site</option>
                    {sites.map((s: any) => {
                      const name = s.site_name || s.site_code || s.name
                      return <option key={s.id} value={name}>{name}</option>
                    })}
                  </select>
                </div>
              </div>
              <div style={{ marginTop: 12 }}>
                <label style={labelStyle}>Issue Description <span style={{ color: '#ef4444' }}>*</span></label>
                <Textarea required rows={4} placeholder="Describe the issue in detail..."
                  value={createForm.issue_description || ''} onChange={e => setCreateForm({ ...createForm, issue_description: e.target.value })}
                  style={{ width: '100%', minHeight: 100, padding: '10px 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff', fontFamily: 'inherit', resize: 'vertical' }} />
              </div>

              {/* Section 2: Activity Context (Optional) */}
              <h4 style={{ margin: '24px 0 16px', color: '#7c3aed', fontSize: '0.875rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: 8 }}>
                <Link size={15} /> Activity Context (Optional)
              </h4>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 16 }}>
                <div>
                  <label style={labelStyle}>Project Name</label>
                  <select value={createForm.project_name || ''} onChange={e => setCreateForm({ ...createForm, project_name: e.target.value })} style={selectStyle}>
                    <option value="">Select Project</option>
                    {projects.map((p: any) => {
                      const name = p.project_name || p.name
                      return <option key={p.id} value={name}>{name}</option>
                    })}
                  </select>
                </div>
                <div>
                  <label style={labelStyle}>Activity Details (Level 4)</label>
                  <input type="text" placeholder="Activity name..." value={createForm.activity_details || ''}
                    onChange={e => setCreateForm({ ...createForm, activity_details: e.target.value })} style={inputStyle} />
                </div>
                <div>
                  <label style={labelStyle}>Segment</label>
                  <input type="text" placeholder="Segment..." value={createForm.segment || ''}
                    onChange={e => setCreateForm({ ...createForm, segment: e.target.value })} style={inputStyle} />
                </div>
                <div>
                  <label style={labelStyle}>Region</label>
                  <input type="text" placeholder="Region..." value={createForm.region || ''}
                    onChange={e => setCreateForm({ ...createForm, region: e.target.value })} style={inputStyle} />
                </div>
              </div>

              {/* Section 3: People */}
              <h4 style={{ margin: '24px 0 16px', color: '#7c3aed', fontSize: '0.875rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: 8 }}>
                <Users size={15} /> People
              </h4>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 16 }}>
                <div>
                  <label style={labelStyle}>Trainer</label>
                  <select value={createForm.trainer_id || ''} onChange={e => setCreateForm({ ...createForm, trainer_id: e.target.value })} style={selectStyle}>
                    <option value="">Select Trainer</option>
                    {employees.map((emp: any) => (
                      <option key={emp.id} value={emp.id}>{emp.employee_name || `${emp.first_name || ''} ${emp.last_name || ''}`.trim()}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label style={labelStyle}>Trainee</label>
                  <select value={createForm.trainee_id || ''} onChange={e => setCreateForm({ ...createForm, trainee_id: e.target.value })} style={selectStyle}>
                    <option value="">Select Trainee</option>
                    {employees.map((emp: any) => (
                      <option key={emp.id} value={emp.id}>{emp.employee_name || `${emp.first_name || ''} ${emp.last_name || ''}`.trim()}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label style={labelStyle}>Resolution Owner</label>
                  <select value={createForm.resolution_owner_id || ''} onChange={e => setCreateForm({ ...createForm, resolution_owner_id: e.target.value })} style={selectStyle}>
                    <option value="">Assign Later</option>
                    {employees.map((emp: any) => (
                      <option key={emp.id} value={emp.id}>{emp.employee_name || `${emp.first_name || ''} ${emp.last_name || ''}`.trim()}</option>
                    ))}
                  </select>
                </div>
              </div>
            </div>
            <DialogFooter>
              <button type="button" onClick={() => { setCreateOpen(false); setCreateForm({}) }}
                style={{ padding: '8px 20px', borderRadius: 8, background: '#f1f5f9', color: '#475569', border: '1px solid #e2e8f0', cursor: 'pointer', fontSize: '0.875rem', fontWeight: 500 }}>
                Cancel
              </button>
              <button type="submit" disabled={createSaving}
                style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '8px 20px', borderRadius: 8, background: '#7c3aed', color: '#fff', border: 'none', cursor: createSaving ? 'not-allowed' : 'pointer', fontSize: '0.875rem', fontWeight: 500, opacity: createSaving ? 0.7 : 1 }}>
                {createSaving ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Send size={14} />}
                Submit Issue
              </button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

    </div>
  )
}


