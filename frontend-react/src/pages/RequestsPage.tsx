import { useEffect, useState, useCallback } from 'react'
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
  Database, ArrowLeftRight, Users, Building2, FolderOpen, Shield,
  MoreHorizontal, ChevronDown, ChevronLeft, ChevronRight,
  Eye, CheckCircle, XCircle, UserPlus, CheckCheck,
  Loader2, Inbox, FileSpreadsheet, Filter, X,
  ArrowRight, Link, Info, AlertTriangle, FileText, Trash2, PlusCircle,
} from 'lucide-react'
import { toast } from 'sonner'
import * as XLSX from 'xlsx'

/* ══════════════════════════════════════════════════════════════
   CATEGORY CONFIGURATION
══════════════════════════════════════════════════════════════ */

type CategoryKey = 'cr' | 'wt' | 'employee' | 'site' | 'project' | 'control'

interface CategoryConfig {
  label: string
  icon: React.FC<any>
  iconColor: string
  iconBg: string
}

const CATEGORY_CONFIG: Record<CategoryKey, CategoryConfig> = {
  cr: { label: 'Activities', icon: Database, iconColor: '#6366f1', iconBg: '#eef2ff' },
  wt: { label: 'Work Transitions', icon: ArrowLeftRight, iconColor: '#f59e0b', iconBg: '#fffbeb' },
  employee: { label: 'Employees', icon: Users, iconColor: '#10b981', iconBg: '#ecfdf5' },
  site: { label: 'Sites', icon: Building2, iconColor: '#ef4444', iconBg: '#fef2f2' },
  project: { label: 'Projects', icon: FolderOpen, iconColor: '#8b5cf6', iconBg: '#f5f3ff' },
  control: { label: 'Controls', icon: Shield, iconColor: '#ec4899', iconBg: '#fdf2f8' },
}

const CATEGORY_ORDER: CategoryKey[] = ['cr', 'wt', 'employee', 'site', 'project', 'control']

/* ── Status & Priority badges ── */
const statusStyles: Record<string, { bg: string; color: string; border: string }> = {
  Pending: { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
  'Under Review': { bg: '#f0f9ff', color: '#0369a1', border: '#7dd3fc' },
  Approved: { bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  Rejected: { bg: '#fef2f2', color: '#b91c1c', border: '#fecaca' },
  Implemented: { bg: '#ecfdf5', color: '#065f46', border: '#6ee7b7' },
  Cancelled: { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' },
}

const priorityStyles: Record<string, { bg: string; color: string; border: string }> = {
  Urgent: { bg: '#fef2f2', color: '#b91c1c', border: '#fecaca' },
  High: { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
  Normal: { bg: '#f0f9ff', color: '#0369a1', border: '#7dd3fc' },
  Low: { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' },
}

function StatusBadge({ status }: { status: string | null }) {
  if (!status) return <span style={{ color: '#94a3b8' }}>-</span>
  const s = statusStyles[status] || statusStyles.Pending
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', padding: '3px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: s.bg, color: s.color, border: `1px solid ${s.border}` }}>
      {status}
    </span>
  )
}

function PriorityBadge({ priority }: { priority: string | null }) {
  const p = priority || 'Normal'
  const s = priorityStyles[p] || priorityStyles.Normal
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', padding: '3px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: s.bg, color: s.color, border: `1px solid ${s.border}` }}>
      {p}
    </span>
  )
}

function fieldLabel(key: string) {
  return key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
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
   MAIN COMPONENT
══════════════════════════════════════════════════════════════ */

export default function RequestsPage() {
  const [currentCategory, setCurrentCategory] = useState<CategoryKey>('cr')
  const [data, setData] = useState<any[]>([])
  const [counts, setCounts] = useState<Record<CategoryKey, number>>({ cr: 0, wt: 0, employee: 0, site: 0, project: 0, control: 0 })
  const [loading, setLoading] = useState(false)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(500)
  const [total, setTotal] = useState(0)

  // Filters
  const [statusFilter, setStatusFilter] = useState('')
  const [priorityFilter, setPriorityFilter] = useState('')

  // Row menu
  const [openMenuId, setOpenMenuId] = useState<number | null>(null)

  // Employees for resolution owner
  const [employees, setEmployees] = useState<any[]>([])

  // View modal
  const [viewOpen, setViewOpen] = useState(false)
  const [viewData, setViewData] = useState<any>(null)
  const [viewLoading, setViewLoading] = useState(false)

  // Action modal
  const [actionOpen, setActionOpen] = useState(false)
  const [actionItem, setActionItem] = useState<any>(null)
  const [actionType, setActionType] = useState<'approve' | 'reject' | 'implement' | 'assign_resolution_owner' | ''>('')
  const [actionComments, setActionComments] = useState('')
  const [actionResolutionOwner, setActionResolutionOwner] = useState('')
  const [actionResolutionOwnerName, setActionResolutionOwnerName] = useState('')
  const [actionSubmitting, setActionSubmitting] = useState(false)

  // Exporting
  const [exporting, setExporting] = useState(false)

  /* ── Load data ── */
  const loadData = useCallback(async () => {
    setLoading(true)
    try {
      let res: any
      if (currentCategory === 'cr') {
        res = await api.getActivityIssues({ page, page_size: pageSize, ...(statusFilter && { status: statusFilter }), ...(priorityFilter && { priority: priorityFilter }) })
      } else {
        res = await api.getUpdateRequests(currentCategory, { page, page_size: pageSize, ...(statusFilter && { status: statusFilter }), ...(priorityFilter && { priority: priorityFilter }) })
      }
      const items = res?.data?.items || res?.items || []
      setData(items)
      setTotal(res?.data?.total || res?.total || items.length)
    } catch (err: any) {
      console.error('Load requests error:', err)
      toast.error('Failed to load requests: ' + (err?.message || 'Unknown error'))
    } finally { setLoading(false) }
  }, [currentCategory, page, pageSize, statusFilter, priorityFilter])

  useEffect(() => { loadData() }, [loadData])

  /* ── Load counts ── */
  useEffect(() => {
    const loadCounts = async () => {
      const cats: CategoryKey[] = ['cr', 'wt', 'employee', 'site', 'project', 'control']
      const results = await Promise.allSettled(
        cats.map(cat =>
          cat === 'cr'
            ? api.getActivityIssues({ page: 1, page_size: 1 })
            : api.getUpdateRequests(cat, { page: 1, page_size: 1 })
        )
      )
      const newCounts: Record<string, number> = {}
      cats.forEach((cat, i) => {
        const r = results[i]
        newCounts[cat] = r.status === 'fulfilled' ? (r.value?.data?.total || r.value?.total || 0) : 0
      })
      setCounts(newCounts as any)
    }
    loadCounts()
  }, [])

  /* ── Load employees ── */
  useEffect(() => {
    const loadEmployees = async () => {
      try {
        const res = await api.getEmployees({ page: 1, page_size: 500 })
        const items = res?.data?.items || []
        setEmployees(items)
      } catch { /* silent */ }
    }
    loadEmployees()
  }, [])

  /* ── Close menu on outside click ── */
  useEffect(() => {
    const handler = () => setOpenMenuId(null)
    document.addEventListener('click', handler)
    return () => document.removeEventListener('click', handler)
  }, [])

  /* ── Switch category ── */
  const switchCategory = (cat: CategoryKey) => {
    setCurrentCategory(cat)
    setPage(1)
    setStatusFilter('')
    setPriorityFilter('')
  }

  /* ── Pagination ── */
  const totalPages = Math.ceil(total / pageSize)

  /* ── Apply/Clear filters ── */
  const applyFilters = () => { setPage(1); loadData() }
  const clearFilters = () => { setStatusFilter(''); setPriorityFilter(''); setPage(1) }

  /* ── View request details ── */
  const handleView = async (row: any) => {
    setOpenMenuId(null)
    setViewLoading(true)
    setViewOpen(true)
    try {
      let res: any
      if (currentCategory === 'cr') {
        res = await api.getActivityIssue(row.id)
      } else {
        res = await api.getUpdateRequest(currentCategory, row.id)
      }
      setViewData(res?.data || res)
    } catch (err: any) {
      toast.error('Failed to load details: ' + err.message)
      setViewOpen(false)
    } finally { setViewLoading(false) }
  }

  /* ── Open action modal ── */
  const handleAction = (row: any, type: 'approve' | 'reject' | 'implement' | 'assign_resolution_owner') => {
    setOpenMenuId(null)
    if (type === 'implement' && row.status !== 'Approved') {
      toast.warning('Request must be Approved before marking as Implemented.')
      return
    }
    setActionItem(row)
    setActionType(type)
    setActionComments('')
    setActionResolutionOwner('')
    setActionResolutionOwnerName('')
    setActionOpen(true)
  }

  /* ── Submit action ── */
  const submitAction = async () => {
    if (!actionItem || !actionType) return
    if (actionType === 'assign_resolution_owner' && !actionResolutionOwner) {
      toast.error('Please select a resolution owner')
      return
    }
    setActionSubmitting(true)
    try {
      const fd = new FormData()
      fd.append('action', actionType)
      fd.append('comments', actionComments)
      if (actionResolutionOwner) {
        fd.append('resolution_owner_id', actionResolutionOwner)
        fd.append('resolution_owner_name', actionResolutionOwnerName)
      }
      if (currentCategory === 'cr') {
        await api.processActivityIssue(actionItem.id, fd)
      } else {
        await api.processUpdateRequest(currentCategory, actionItem.id, fd)
      }
      const actionLabels: Record<string, string> = { approve: 'approved', reject: 'rejected', implement: 'marked as implemented', assign_resolution_owner: 'owner assigned' }
      toast.success(`Request ${actionLabels[actionType] || 'processed'} successfully`)
      setActionOpen(false)
      loadData()
    } catch (err: any) {
      toast.error('Action failed: ' + err.message)
    } finally { setActionSubmitting(false) }
  }

  /* ── Export to Excel ── */
  const handleExport = async () => {
    setExporting(true)
    try {
      let res: any
      if (currentCategory === 'cr') {
        res = await api.getActivityIssues({ page: 1, page_size: 99999, ...(statusFilter && { status: statusFilter }), ...(priorityFilter && { priority: priorityFilter }) })
      } else {
        res = await api.getUpdateRequests(currentCategory, { page: 1, page_size: 99999, ...(statusFilter && { status: statusFilter }) })
      }
      const items = res?.data?.items || []
      if (!items.length) { toast.warning('No data to export'); return }
      const exportData = items.map((r: any) => ({
        'Request #': r.request_number || '',
        'Type': r.request_type || '',
        'Reason': r.reason_for_change || '',
        'Fields': Array.isArray(r.fields_to_update) ? r.fields_to_update.join(', ') : '',
        'Requested By': r.requested_by || '',
        'Email': r.requested_by_email || '',
        'Status': r.status || '',
        'Priority': r.priority || '',
        'Resolution Owner': r.resolution_owner || '',
        'Date': r.request_date ? new Date(r.request_date).toLocaleDateString() : '',
        'Comments': r.comments || '',
      }))
      const ws = XLSX.utils.json_to_sheet(exportData)
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, 'Requests')
      XLSX.writeFile(wb, `Update_Requests_${currentCategory}_${new Date().toISOString().slice(0, 10)}.xlsx`)
      toast.success(`Exported ${items.length} records`)
    } catch (err: any) {
      toast.error('Export failed: ' + err.message)
    } finally { setExporting(false) }
  }


  /* ══════════════════════════════════════════════════════════════
     RENDER
  ══════════════════════════════════════════════════════════════ */

  return (
    <div>
      {/* ── Category Tiles ── */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: 14, marginBottom: 24 }}>
        {CATEGORY_ORDER.map(key => {
          const cfg = CATEGORY_CONFIG[key]
          const Icon = cfg.icon
          const isActive = key === currentCategory
          return (
            <div key={key} onClick={() => switchCategory(key)}
              style={{
                background: isActive ? cfg.iconBg : '#fff', borderRadius: 10, padding: '16px 14px',
                border: `2px solid ${isActive ? cfg.iconColor : '#e2e8f0'}`, cursor: 'pointer',
                transition: 'all 0.2s', textAlign: 'center',
                boxShadow: isActive ? `0 0 0 3px ${cfg.iconColor}20` : 'none',
              }}>
              <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 8 }}>
                <div style={{ width: 36, height: 36, borderRadius: 8, background: cfg.iconBg, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Icon size={18} color={cfg.iconColor} />
                </div>
              </div>
              <div style={{ fontSize: '0.75rem', fontWeight: 500, color: '#64748b', marginBottom: 4 }}>{cfg.label}</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 700, color: cfg.iconColor }}>{counts[key]?.toLocaleString() || '0'}</div>
            </div>
          )
        })}
      </div>

      {/* ── Filters Bar ── */}
      <div style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: 10, padding: '14px 20px', marginBottom: 16, display: 'flex', alignItems: 'center', gap: 14, flexWrap: 'wrap' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <label style={{ fontSize: '0.813rem', fontWeight: 500, color: '#64748b' }}>Status:</label>
          <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)}
            style={{ padding: '6px 12px', borderRadius: 6, border: '1px solid #e2e8f0', fontSize: '0.813rem', color: '#334155', background: '#fff' }}>
            <option value="">All Statuses</option>
            {['Pending', 'Under Review', 'Approved', 'Rejected', 'Implemented', 'Cancelled'].map(s => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <label style={{ fontSize: '0.813rem', fontWeight: 500, color: '#64748b' }}>Priority:</label>
          <select value={priorityFilter} onChange={e => setPriorityFilter(e.target.value)}
            style={{ padding: '6px 12px', borderRadius: 6, border: '1px solid #e2e8f0', fontSize: '0.813rem', color: '#334155', background: '#fff' }}>
            <option value="">All Priorities</option>
            {['Urgent', 'High', 'Normal', 'Low'].map(p => <option key={p} value={p}>{p}</option>)}
          </select>
        </div>
        <Button size="sm" onClick={applyFilters} style={{ gap: 6 }}>
          <Filter size={13} /> Apply
        </Button>
        <Button size="sm" variant="secondary" onClick={clearFilters} style={{ gap: 6 }}>
          <X size={13} /> Clear
        </Button>
        <div style={{ marginLeft: 'auto' }}>
          <Button size="sm" variant="success" onClick={handleExport} disabled={exporting} style={{ gap: 6 }}>
            {exporting ? <Loader2 size={13} style={{ animation: 'spin 1s linear infinite' }} /> : <FileSpreadsheet size={13} />}
            Export
          </Button>
        </div>
      </div>

      {/* ── Data Table Card ── */}
      <div style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '0.75rem', overflow: 'hidden' }}>
        {/* Card Header */}
        <div style={{ padding: '14px 24px', borderBottom: '1px solid #f1f5f9', background: '#f8fafc', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <h3 style={{ fontSize: '0.938rem', fontWeight: 600, color: '#0f172a', margin: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
            <FileText size={16} color="#8b5cf6" />
            {CATEGORY_CONFIG[currentCategory].label} Update Requests
          </h3>
          <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
            <span style={{ fontSize: '0.813rem', color: '#64748b' }}>Show</span>
            <select value={pageSize} onChange={e => { setPageSize(Number(e.target.value)); setPage(1) }}
              style={{ height: 30, padding: '0 8px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.813rem', color: '#334155', background: '#fff' }}>
              {[25, 50, 100, 200].map(s => <option key={s} value={s}>{s}</option>)}
            </select>
            <span style={{ fontSize: '0.813rem', color: '#64748b' }}>entries</span>
          </div>
        </div>

        {/* Table */}
        {loading ? (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '48px 0', gap: 8 }}>
            <Loader2 size={22} style={{ animation: 'spin 1s linear infinite', color: '#7c3aed' }} />
            <span style={{ fontSize: '0.875rem', color: '#64748b' }}>Loading requests...</span>
          </div>
        ) : (
          <>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead>
                  <tr>
                    {['Request #', 'Type', 'Fields / Reason', 'Requested By', 'Status', 'Priority', 'Resolution Owner', 'Date', 'Actions'].map(h => (
                      <th key={h} style={{ background: '#f8fafc', color: '#475569', fontWeight: 600, fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.04em', padding: '12px 14px', borderBottom: '1px solid #e2e8f0', textAlign: 'left', whiteSpace: 'nowrap' }}>
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.length === 0 ? (
                    <tr>
                      <td colSpan={9} style={{ padding: 48, textAlign: 'center', color: '#94a3b8' }}>
                        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8 }}>
                          <Inbox size={32} color="#cbd5e1" />
                          <span style={{ fontSize: '0.875rem', fontWeight: 500 }}>No requests found</span>
                        </div>
                      </td>
                    </tr>
                  ) : data.map((row: any) => {
                    const status = row.status || 'Pending'
                    const isPending = status === 'Pending' || status === 'Under Review'
                    const isApproved = status === 'Approved'
                    const isClosed = status === 'Cancelled' || status === 'Rejected' || status === 'Implemented'

                    return (
                      <tr key={row.id} style={{ transition: 'background 0.1s' }} onMouseEnter={e => e.currentTarget.style.background = '#f8fafc'} onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                        {/* Request # */}
                        <td style={{ padding: '11px 14px', fontSize: '0.875rem', color: '#0f172a', borderBottom: '1px solid #f1f5f9', fontWeight: 600 }}>
                          {row.request_number || '-'}
                          {row.linked_issue_number && (
                            <span style={{ display: 'block', marginTop: 3, fontSize: '0.688rem', background: '#fffbeb', color: '#92400e', padding: '1px 6px', borderRadius: 4, display: 'inline-flex', alignItems: 'center', gap: 3 }}>
                              <Link size={9} /> {row.linked_issue_number}
                            </span>
                          )}
                        </td>
                        {/* Type */}
                        <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}>
                          <span style={{ fontSize: '0.75rem', fontWeight: 500, background: '#eff6ff', color: '#1e40af', padding: '3px 8px', borderRadius: 4, border: '1px solid #bfdbfe' }}>
                            {row.request_type || '-'}
                          </span>
                        </td>
                        {/* Fields / Reason */}
                        <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9', maxWidth: 260 }}>
                          {row.fields_to_update && Array.isArray(row.fields_to_update) && row.fields_to_update.length > 0 && (
                            <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', marginBottom: 4 }}>
                              {row.fields_to_update.slice(0, 3).map((f: string) => (
                                <span key={f} style={{ fontSize: '0.688rem', background: '#f1f5f9', color: '#475569', padding: '2px 6px', borderRadius: 4 }}>{f}</span>
                              ))}
                              {row.fields_to_update.length > 3 && <span style={{ fontSize: '0.688rem', color: '#94a3b8' }}>+{row.fields_to_update.length - 3} more</span>}
                            </div>
                          )}
                          <div style={{ fontSize: '0.75rem', color: '#64748b' }}>{truncateText(row.reason_for_change, 50)}</div>
                        </td>
                        {/* Requested By */}
                        <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}>
                          <div style={{ fontSize: '0.813rem', color: '#334155', fontWeight: 500 }}>{row.requested_by || '-'}</div>
                          {row.requested_by_email && <div style={{ fontSize: '0.688rem', color: '#94a3b8' }}>{row.requested_by_email}</div>}
                        </td>
                        {/* Status */}
                        <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}><StatusBadge status={status} /></td>
                        {/* Priority */}
                        <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}><PriorityBadge priority={row.priority} /></td>
                        {/* Resolution Owner */}
                        <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}>
                          {row.resolution_owner ? (
                            <span style={{ display: 'inline-flex', alignItems: 'center', gap: 5, fontSize: '0.75rem', color: '#334155' }}>
                              <CheckCircle size={11} color="#10b981" /> {row.resolution_owner}
                            </span>
                          ) : (
                            <span style={{ fontSize: '0.688rem', color: '#94a3b8', fontStyle: 'italic' }}>Unassigned</span>
                          )}
                        </td>
                        {/* Date */}
                        <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9', fontSize: '0.75rem', color: '#64748b', whiteSpace: 'nowrap' }}>
                          {formatDate(row.request_date)}
                        </td>
                        {/* Actions */}
                        <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9', position: 'relative' }}>
                          <div style={{ position: 'relative', display: 'inline-block' }}>
                            <button onClick={e => { e.stopPropagation(); setOpenMenuId(openMenuId === row.id ? null : row.id) }}
                              style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '5px 12px', fontSize: '0.75rem', fontWeight: 500, background: '#fff', color: '#475569', border: '1px solid #e2e8f0', borderRadius: 6, cursor: 'pointer', whiteSpace: 'nowrap', transition: 'all 0.15s' }}>
                              <MoreHorizontal size={13} /> Actions <ChevronDown size={10} style={{ color: '#94a3b8', transform: openMenuId === row.id ? 'rotate(180deg)' : 'none', transition: 'transform 0.2s' }} />
                            </button>
                            {openMenuId === row.id && (
                              <div style={{ position: 'absolute', right: 0, top: 'calc(100% + 4px)', zIndex: 9999, background: '#fff', border: '1px solid #e2e8f0', borderRadius: 8, boxShadow: '0 8px 24px rgba(0,0,0,0.12)', minWidth: 210, overflow: 'hidden' }}>
                                <button onClick={() => handleView(row)} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#475569', cursor: 'pointer', border: 'none', background: 'transparent', width: '100%', textAlign: 'left' }} onMouseEnter={e => e.currentTarget.style.background = '#f8fafc'} onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                                  <Eye size={14} color="#3b82f6" /> View Details
                                </button>
                                {isPending && (<>
                                  <div style={{ height: 1, background: '#f1f5f9', margin: '2px 0' }} />
                                  <button onClick={() => handleAction(row, 'approve')} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#475569', cursor: 'pointer', border: 'none', background: 'transparent', width: '100%', textAlign: 'left' }} onMouseEnter={e => e.currentTarget.style.background = '#f8fafc'} onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                                    <CheckCircle size={14} color="#10b981" /> Approve
                                  </button>
                                  <button onClick={() => handleAction(row, 'reject')} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#475569', cursor: 'pointer', border: 'none', background: 'transparent', width: '100%', textAlign: 'left' }} onMouseEnter={e => e.currentTarget.style.background = '#fef2f2'} onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                                    <XCircle size={14} color="#ef4444" /> Reject
                                  </button>
                                </>)}
                                {!isClosed && (<>
                                  <div style={{ height: 1, background: '#f1f5f9', margin: '2px 0' }} />
                                  <button onClick={() => handleAction(row, 'assign_resolution_owner')} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#475569', cursor: 'pointer', border: 'none', background: 'transparent', width: '100%', textAlign: 'left' }} onMouseEnter={e => e.currentTarget.style.background = '#f8fafc'} onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                                    <UserPlus size={14} color="#f59e0b" /> Assign Resolution Owner
                                  </button>
                                </>)}
                                {isApproved && (<>
                                  <div style={{ height: 1, background: '#f1f5f9', margin: '2px 0' }} />
                                  <button onClick={() => handleAction(row, 'implement')} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#475569', cursor: 'pointer', border: 'none', background: 'transparent', width: '100%', textAlign: 'left' }} onMouseEnter={e => e.currentTarget.style.background = '#ecfdf5'} onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                                    <CheckCheck size={14} color="#10b981" /> Mark as Implemented
                                  </button>
                                </>)}
                              </div>
                            )}
                          </div>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '14px 20px', borderTop: '1px solid #f1f5f9' }}>
              <span style={{ fontSize: '0.813rem', color: '#64748b' }}>
                {total > 0 ? `Showing ${(page - 1) * pageSize + 1} to ${Math.min(page * pageSize, total)} of ${total.toLocaleString()} requests` : 'No requests found'}
              </span>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <button disabled={page <= 1} onClick={() => setPage(p => p - 1)} style={{ width: 32, height: 32, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', borderRadius: 6, border: '1px solid #e2e8f0', background: '#fff', color: page <= 1 ? '#cbd5e1' : '#475569', cursor: page <= 1 ? 'not-allowed' : 'pointer' }}>
                  <ChevronLeft size={16} />
                </button>
                <span style={{ fontSize: '0.813rem', color: '#475569', padding: '0 10px', fontWeight: 500 }}>Page {page} of {totalPages || 1}</span>
                <button disabled={page >= totalPages} onClick={() => setPage(p => p + 1)} style={{ width: 32, height: 32, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', borderRadius: 6, border: '1px solid #e2e8f0', background: '#fff', color: page >= totalPages ? '#cbd5e1' : '#475569', cursor: page >= totalPages ? 'not-allowed' : 'pointer' }}>
                  <ChevronRight size={16} />
                </button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* ══════════════════════════════════════════════════════════
          VIEW DETAILS MODAL
      ══════════════════════════════════════════════════════════ */}
      <Dialog open={viewOpen} onOpenChange={setViewOpen}>
        <DialogContent size="xl">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <Info size={18} color="#7c3aed" />
              Request Details {viewData?.request?.request_number || viewData?.request_number || ''}
            </DialogTitle>
          </DialogHeader>
          <div style={{ padding: '4px 24px 20px', maxHeight: '72vh', overflowY: 'auto' }}>
            {viewLoading ? (
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 48, gap: 8 }}>
                <Loader2 size={22} style={{ animation: 'spin 1s linear infinite', color: '#7c3aed' }} />
                <span style={{ fontSize: '0.875rem', color: '#64748b' }}>Loading details...</span>
              </div>
            ) : viewData && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
                {/* ── Request Info Grid ── */}
                {(() => {
                  const req = currentCategory === 'cr' ? viewData.request || viewData : viewData
                  return (
                    <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 10, padding: 18 }}>
                      <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#0f172a', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8, margin: '0 0 14px' }}>
                        <FileText size={14} color="#6366f1" /> Request Information
                      </h4>
                      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 14 }}>
                        {[
                          { label: 'Request #', value: req.request_number },
                          { label: 'Status', value: req.status, badge: true },
                          { label: 'Type', value: req.request_type },
                          ...(currentCategory !== 'cr' && req.record_code ? [{ label: 'Record Code', value: req.record_code }] : []),
                          { label: 'Priority', value: req.priority, priorityBadge: true },
                          { label: 'Requested By', value: req.requested_by },
                          { label: 'Request Date', value: formatDate(req.request_date) },
                        ].map((field, i) => (
                          <div key={i}>
                            <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 4 }}>{field.label}</div>
                            <div style={{ fontSize: '0.813rem', color: '#0f172a', fontWeight: 500 }}>
                              {field.badge ? <StatusBadge status={field.value} /> : field.priorityBadge ? <PriorityBadge priority={field.value} /> : (field.value || '-')}
                            </div>
                          </div>
                        ))}
                      </div>
                      {req.reason_for_change && (
                        <div style={{ marginTop: 14, padding: '10px 14px', background: '#fffbeb', border: '1px solid #fef3c7', borderRadius: 8 }}>
                          <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#92400e', textTransform: 'uppercase', marginBottom: 4 }}>Reason for Change</div>
                          <div style={{ fontSize: '0.813rem', color: '#451a03' }}>{req.reason_for_change}</div>
                        </div>
                      )}
                    </div>
                  )
                })()}

                {/* ── Activity Reference (cr category only) ── */}
                {currentCategory === 'cr' && viewData.activity && (
                  <div style={{ background: '#e0e7ff', border: '1px solid #c7d2fe', borderRadius: 10, padding: 18 }}>
                    <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#4338ca', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8, margin: '0 0 14px' }}>
                      <Database size={14} color="#6366f1" /> Activity Reference Keys
                    </h4>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 14 }}>
                      <div style={{ gridColumn: '1 / -1' }}>
                        <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 4 }}>Activity Name</div>
                        <div style={{ fontSize: '0.875rem', color: '#312e81', fontWeight: 600 }}>{viewData.activity.activity_name || '-'}</div>
                      </div>
                      {[
                        { label: 'Activity ID', value: viewData.activity.activity_id, mono: true },
                        { label: 'Line Number', value: viewData.activity.line_number, mono: true, bold: true },
                        { label: 'Site Code', value: viewData.activity.site_code, mono: true },
                        { label: 'Site Name', value: viewData.activity.site_name },
                        { label: 'Employee ID', value: viewData.activity.employee_id, mono: true },
                        { label: 'First Owner', value: viewData.activity.first_owner },
                        { label: 'Control ID', value: viewData.activity.control_id, mono: true },
                        { label: 'CRM ID', value: viewData.activity.crm_id, mono: true },
                        { label: 'Region / Segment', value: viewData.activity.region || viewData.activity.segment },
                      ].map((field, i) => (
                        <div key={i}>
                          <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 4 }}>{field.label}</div>
                          <div style={{ fontSize: '0.813rem', color: '#312e81', fontWeight: field.bold ? 600 : 500, fontFamily: field.mono ? 'monospace' : 'inherit' }}>{field.value || '-'}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* ── Linked Issue (cr category only) ── */}
                {currentCategory === 'cr' && viewData.linked_issue && (
                  <div style={{ background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 10, padding: 18 }}>
                    <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#0f172a', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8, margin: '0 0 14px' }}>
                      <AlertTriangle size={14} color="#ef4444" /> Linked Issue
                    </h4>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 14 }}>
                      {[
                        { label: 'Issue Number', value: viewData.linked_issue.issue_number },
                        { label: 'Issue Type', value: viewData.linked_issue.issue_type },
                        { label: 'Priority', value: viewData.linked_issue.priority },
                        { label: 'Status', value: viewData.linked_issue.status },
                        { label: 'Raised By', value: viewData.linked_issue.raised_by },
                        { label: 'Date Raised', value: formatDate(viewData.linked_issue.date_raised) },
                      ].map((field, i) => (
                        <div key={i}>
                          <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 4 }}>{field.label}</div>
                          <div style={{ fontSize: '0.813rem', color: '#0f172a', fontWeight: 500 }}>{field.value || '-'}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* ── Field Changes (non-cr categories) ── */}
                {currentCategory !== 'cr' && viewData.requested_changes && (
                  <div style={{ background: '#fef3c7', border: '1px solid #fde68a', borderRadius: 10, padding: 18 }}>
                    <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#78350f', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8, margin: '0 0 14px' }}>
                      <ArrowRight size={14} color="#f59e0b" /> Requested Field Changes
                    </h4>
                    {/* Edit Request */}
                    {viewData.request_type === 'Edit' && viewData.requested_changes.fields_to_update && (() => {
                      const current = viewData.requested_changes.current_value
                      const expected = viewData.requested_changes.expected_value
                      const isObj = typeof current === 'object' && current !== null
                      if (isObj) {
                        return (
                          <div style={{ overflowX: 'auto' }}>
                            <table style={{ width: '100%', borderCollapse: 'collapse', borderRadius: 8, overflow: 'hidden' }}>
                              <thead>
                                <tr>
                                  <th style={{ background: '#f1f5f9', padding: '10px 14px', fontSize: '0.75rem', fontWeight: 600, textAlign: 'left', color: '#475569', borderBottom: '1px solid #e2e8f0' }}>Field</th>
                                  <th style={{ background: '#f1f5f9', padding: '10px 14px', fontSize: '0.75rem', fontWeight: 600, textAlign: 'left', color: '#475569', borderBottom: '1px solid #e2e8f0' }}>Current Value</th>
                                  <th style={{ background: '#f1f5f9', padding: '10px 14px', fontSize: '0.75rem', fontWeight: 600, textAlign: 'left', color: '#475569', borderBottom: '1px solid #e2e8f0' }}>New Value</th>
                                </tr>
                              </thead>
                              <tbody>
                                {Object.keys(current || {}).map(k => (
                                  <tr key={k}>
                                    <td style={{ padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#334155', borderBottom: '1px solid #f1f5f9' }}>{fieldLabel(k)}</td>
                                    <td style={{ padding: '10px 14px', fontSize: '0.813rem', color: '#94a3b8', borderBottom: '1px solid #f1f5f9' }}>{current[k] ?? '-'}</td>
                                    <td style={{ padding: '10px 14px', fontSize: '0.813rem', color: '#059669', fontWeight: 600, borderBottom: '1px solid #f1f5f9' }}>{expected?.[k] ?? '-'}</td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        )
                      } else {
                        return (
                          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14 }}>
                            <div>
                              <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#ef4444', textTransform: 'uppercase', marginBottom: 4 }}>Current Value</div>
                              <div style={{ fontSize: '0.813rem', color: '#334155', padding: '8px 12px', background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 6 }}>{String(current ?? '-')}</div>
                            </div>
                            <div>
                              <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#10b981', textTransform: 'uppercase', marginBottom: 4 }}>New Value</div>
                              <div style={{ fontSize: '0.813rem', color: '#334155', padding: '8px 12px', background: '#ecfdf5', border: '1px solid #a7f3d0', borderRadius: 6 }}>{String(expected ?? '-')}</div>
                            </div>
                          </div>
                        )
                      }
                    })()}
                    {/* Add Request */}
                    {viewData.request_type === 'Add' && viewData.requested_changes?.new_record_data && (
                      <div style={{ overflowX: 'auto' }}>
                        <div style={{ marginBottom: 8, display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.75rem', color: '#10b981', fontWeight: 500 }}>
                          <PlusCircle size={13} /> New Record Data
                        </div>
                        <table style={{ width: '100%', borderCollapse: 'collapse', borderRadius: 8, overflow: 'hidden' }}>
                          <thead>
                            <tr>
                              <th style={{ background: '#ecfdf5', padding: '10px 14px', fontSize: '0.75rem', fontWeight: 600, textAlign: 'left', color: '#047857', borderBottom: '1px solid #a7f3d0' }}>Field</th>
                              <th style={{ background: '#ecfdf5', padding: '10px 14px', fontSize: '0.75rem', fontWeight: 600, textAlign: 'left', color: '#047857', borderBottom: '1px solid #a7f3d0' }}>Value</th>
                            </tr>
                          </thead>
                          <tbody>
                            {Object.entries(viewData.requested_changes.new_record_data).map(([k, v]) => (
                              <tr key={k}>
                                <td style={{ padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#334155', borderBottom: '1px solid #f1f5f9' }}>{fieldLabel(k)}</td>
                                <td style={{ padding: '10px 14px', fontSize: '0.813rem', color: '#0f172a', borderBottom: '1px solid #f1f5f9' }}>{String(v ?? '-')}</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    )}
                    {/* Delete Request */}
                    {viewData.request_type === 'Delete' && (
                      <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '12px 16px', background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 8 }}>
                        <Trash2 size={16} color="#ef4444" />
                        <div>
                          <div style={{ fontSize: '0.813rem', fontWeight: 600, color: '#991b1b' }}>Deletion Requested</div>
                          <div style={{ fontSize: '0.75rem', color: '#7f1d1d' }}>
                            Record: {viewData.requested_changes.record_code || viewData.requested_changes.record_id || '-'}
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {/* ── Resolution / Approval Info ── */}
                {(() => {
                  const req = currentCategory === 'cr' ? viewData.request || viewData : viewData
                  if (!req.approved_by && !req.implemented_by && !req.uploaded_file) return null
                  return (
                    <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 10, padding: 18 }}>
                      <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#0f172a', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8, margin: '0 0 14px' }}>
                        <CheckCheck size={14} color="#10b981" /> Resolution Details
                      </h4>
                      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 14 }}>
                        {req.approved_by && <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>Approved By</div><div style={{ fontSize: '0.813rem', color: '#0f172a', fontWeight: 500 }}>{req.approved_by}</div></div>}
                        {req.approval_comments && <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>Approval Comments</div><div style={{ fontSize: '0.813rem', color: '#0f172a' }}>{req.approval_comments}</div></div>}
                        {req.implemented_by && <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>Implemented By</div><div style={{ fontSize: '0.813rem', color: '#0f172a', fontWeight: 500 }}>{req.implemented_by}</div></div>}
                        {req.resolution_owner && <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>Resolution Owner</div><div style={{ fontSize: '0.813rem', color: '#0f172a', fontWeight: 500 }}>{req.resolution_owner}</div></div>}
                      </div>
                      {req.uploaded_file && (
                        <div style={{ marginTop: 14 }}>
                          <a href={`/api/uploads/${req.uploaded_file}`} target="_blank" rel="noreferrer"
                            style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 14px', borderRadius: 6, background: '#eff6ff', color: '#2563eb', fontSize: '0.75rem', fontWeight: 500, border: '1px solid #bfdbfe', textDecoration: 'none' }}>
                            <FileText size={13} /> Download Attached File
                          </a>
                        </div>
                      )}
                    </div>
                  )
                })()}
              </div>
            )}
          </div>
        </DialogContent>
      </Dialog>

      {/* ══════════════════════════════════════════════════════════
          ACTION / PROCESS MODAL
      ══════════════════════════════════════════════════════════ */}
      <Dialog open={actionOpen} onOpenChange={setActionOpen}>
        <DialogContent size="lg">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              {actionType === 'approve' && <><CheckCircle size={18} color="#10b981" /> Approve Request</>}
              {actionType === 'reject' && <><XCircle size={18} color="#ef4444" /> Reject Request</>}
              {actionType === 'implement' && <><CheckCheck size={18} color="#10b981" /> Mark as Implemented</>}
              {actionType === 'assign_resolution_owner' && <><UserPlus size={18} color="#f59e0b" /> Assign Resolution Owner</>}
            </DialogTitle>
          </DialogHeader>
          <div style={{ padding: '4px 24px 20px', maxHeight: '72vh', overflowY: 'auto' }}>
            {actionItem && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
                {/* Request Summary */}
                <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 10, padding: 16 }}>
                  <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#0f172a', margin: '0 0 12px', display: 'flex', alignItems: 'center', gap: 8 }}>
                    <FileText size={14} color="#6366f1" /> Request Summary
                  </h4>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 12 }}>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 3 }}>Request #</div>
                      <div style={{ fontSize: '0.813rem', color: '#0f172a', fontWeight: 500 }}>{actionItem.request_number || '-'}</div>
                    </div>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 3 }}>Status</div>
                      <StatusBadge status={actionItem.status} />
                    </div>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 3 }}>Requested By</div>
                      <div style={{ fontSize: '0.813rem', color: '#0f172a', fontWeight: 500 }}>{actionItem.requested_by || '-'}</div>
                    </div>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 3 }}>Type</div>
                      <div style={{ fontSize: '0.813rem', color: '#0f172a', fontWeight: 500 }}>{actionItem.request_type || '-'}</div>
                    </div>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 3 }}>Priority</div>
                      <PriorityBadge priority={actionItem.priority} />
                    </div>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 3 }}>Date</div>
                      <div style={{ fontSize: '0.813rem', color: '#0f172a' }}>{formatDate(actionItem.request_date)}</div>
                    </div>
                  </div>
                  {actionItem.reason_for_change && (
                    <div style={{ marginTop: 12, padding: '8px 12px', background: '#fffbeb', border: '1px solid #fef3c7', borderRadius: 6 }}>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#92400e', textTransform: 'uppercase', marginBottom: 3 }}>Reason</div>
                      <div style={{ fontSize: '0.813rem', color: '#451a03' }}>{actionItem.reason_for_change}</div>
                    </div>
                  )}
                </div>

                {/* Activity reference (cr only) */}
                {currentCategory === 'cr' && actionItem.activity_name && (
                  <div style={{ background: '#e0e7ff', border: '1px solid #c7d2fe', borderRadius: 10, padding: 16 }}>
                    <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#4338ca', margin: '0 0 10px', display: 'flex', alignItems: 'center', gap: 8 }}>
                      <Database size={14} color="#6366f1" /> Activity Reference Keys
                    </h4>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 10 }}>
                      <div style={{ gridColumn: '1 / -1' }}><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', marginBottom: 3 }}>Activity Name</div><div style={{ fontSize: '0.875rem', color: '#312e81', fontWeight: 600 }}>{actionItem.activity_name}</div></div>
                      <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', marginBottom: 3 }}>Activity ID</div><div style={{ fontSize: '0.813rem', color: '#312e81', fontFamily: 'monospace' }}>{actionItem.activity_id || '-'}</div></div>
                      <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', marginBottom: 3 }}>Line Number</div><div style={{ fontSize: '0.813rem', color: '#312e81', fontFamily: 'monospace', fontWeight: 600 }}>{actionItem.line_number || '-'}</div></div>
                      <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', marginBottom: 3 }}>Site Code</div><div style={{ fontSize: '0.813rem', color: '#312e81', fontFamily: 'monospace' }}>{actionItem.site_code || '-'}</div></div>
                      <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', marginBottom: 3 }}>Site Name</div><div style={{ fontSize: '0.813rem', color: '#312e81' }}>{actionItem.site_name || '-'}</div></div>
                      <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', marginBottom: 3 }}>Employee ID</div><div style={{ fontSize: '0.813rem', color: '#312e81', fontFamily: 'monospace' }}>{actionItem.employee_id || '-'}</div></div>
                      <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', marginBottom: 3 }}>Owner</div><div style={{ fontSize: '0.813rem', color: '#312e81' }}>{actionItem.first_owner || '-'}</div></div>
                      <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', marginBottom: 3 }}>Control ID</div><div style={{ fontSize: '0.813rem', color: '#312e81', fontFamily: 'monospace' }}>{actionItem.control_id || '-'}</div></div>
                      <div><div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#4338ca', textTransform: 'uppercase', marginBottom: 3 }}>Region / Segment</div><div style={{ fontSize: '0.813rem', color: '#312e81' }}>{actionItem.region || actionItem.segment || '-'}</div></div>
                    </div>
                  </div>
                )}

                {/* Fields to Update (if exists) */}
                {actionItem.fields_to_update && Array.isArray(actionItem.fields_to_update) && actionItem.fields_to_update.length > 0 && (
                  <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 10, padding: 16 }}>
                    <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#0f172a', margin: '0 0 10px', display: 'flex', alignItems: 'center', gap: 8 }}>
                      <ArrowRight size={14} color="#6366f1" /> Fields to Update
                    </h4>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                      {actionItem.fields_to_update.map((field: string, idx: number) => (
                        <span key={idx} style={{ fontSize: '0.75rem', background: '#f1f5f9', color: '#475569', padding: '4px 10px', borderRadius: 6, border: '1px solid #e2e8f0' }}>
                          {field}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Field Changes Display (CR category - structured format) */}
                {currentCategory === 'cr' && actionItem.current_value && actionItem.expected_value && (() => {
                  const current = actionItem.current_value
                  const expected = actionItem.expected_value
                  const isObj = typeof current === 'object' && current !== null && !Array.isArray(current)
                  if (isObj) {
                    return (
                      <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 10, padding: 16 }}>
                        <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#0f172a', margin: '0 0 10px', display: 'flex', alignItems: 'center', gap: 8 }}>
                          <ArrowRight size={14} color="#6366f1" /> Field Changes
                        </h4>
                        <div style={{ overflowX: 'auto' }}>
                          <table style={{ width: '100%', borderCollapse: 'collapse', borderRadius: 8, overflow: 'hidden' }}>
                            <thead>
                              <tr>
                                <th style={{ background: '#f1f5f9', padding: '10px 14px', fontSize: '0.75rem', fontWeight: 600, textAlign: 'left', color: '#475569', borderBottom: '1px solid #e2e8f0' }}>Field</th>
                                <th style={{ background: '#f1f5f9', padding: '10px 14px', fontSize: '0.75rem', fontWeight: 600, textAlign: 'left', color: '#475569', borderBottom: '1px solid #e2e8f0' }}>Current Value</th>
                                <th style={{ background: '#f1f5f9', padding: '10px 14px', fontSize: '0.75rem', fontWeight: 600, textAlign: 'center', color: '#475569', borderBottom: '1px solid #e2e8f0', width: 40 }}></th>
                                <th style={{ background: '#f1f5f9', padding: '10px 14px', fontSize: '0.75rem', fontWeight: 600, textAlign: 'left', color: '#475569', borderBottom: '1px solid #e2e8f0' }}>New Value</th>
                              </tr>
                            </thead>
                            <tbody>
                              {Object.keys(current).map(k => (
                                <tr key={k}>
                                  <td style={{ padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#334155', borderBottom: '1px solid #f1f5f9' }}>{fieldLabel(k)}</td>
                                  <td style={{ padding: '10px 14px', fontSize: '0.813rem', color: '#94a3b8', borderBottom: '1px solid #f1f5f9' }}>{String(current[k] ?? '-')}</td>
                                  <td style={{ padding: '10px 14px', borderBottom: '1px solid #f1f5f9', textAlign: 'center' }}><ArrowRight size={14} color="#6366f1" /></td>
                                  <td style={{ padding: '10px 14px', fontSize: '0.813rem', color: '#059669', fontWeight: 600, borderBottom: '1px solid #f1f5f9' }}>{String(expected?.[k] ?? '-')}</td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    )
                  }
                  return null
                })()}

                {/* Current/Expected Values (CR category - legacy plain text format) */}
                {currentCategory === 'cr' && actionItem.current_value && actionItem.expected_value && typeof actionItem.current_value !== 'object' && (
                  <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 10, padding: 16 }}>
                    <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#0f172a', margin: '0 0 10px', display: 'flex', alignItems: 'center', gap: 8 }}>
                      <ArrowRight size={14} color="#6366f1" /> Requested Changes
                    </h4>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14 }}>
                      <div>
                        <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>Current Value</div>
                        <div style={{ fontSize: '0.813rem', color: '#334155', padding: '8px 12px', background: '#f1f5f9', border: '1px solid #e2e8f0', borderRadius: 6 }}>{String(actionItem.current_value)}</div>
                      </div>
                      <div>
                        <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#059669', textTransform: 'uppercase', marginBottom: 4 }}>Expected Value</div>
                        <div style={{ fontSize: '0.813rem', color: '#334155', padding: '8px 12px', background: '#ecfdf5', border: '1px solid #a7f3d0', borderRadius: 6, fontWeight: 600 }}>{String(actionItem.expected_value)}</div>
                      </div>
                    </div>
                  </div>
                )}

                {/* Uploaded File (if exists) */}
                {actionItem.uploaded_file && (
                  <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 10, padding: 16 }}>
                    <h4 style={{ fontSize: '0.813rem', fontWeight: 600, color: '#0f172a', margin: '0 0 10px', display: 'flex', alignItems: 'center', gap: 8 }}>
                      <FileText size={14} color="#6366f1" /> Attached File
                    </h4>
                    <a href={`/api/uploads/${actionItem.uploaded_file}`} target="_blank" rel="noreferrer"
                      style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 14px', borderRadius: 6, background: '#eff6ff', color: '#2563eb', fontSize: '0.75rem', fontWeight: 500, border: '1px solid #bfdbfe', textDecoration: 'none' }}>
                      <FileText size={13} /> Download File
                    </a>
                  </div>
                )}

                {/* Resolution Owner Dropdown (assign action) */}
                {actionType === 'assign_resolution_owner' && (
                  <div>
                    <Label style={{ marginBottom: 6, display: 'block', fontWeight: 600, fontSize: '0.813rem' }}>Resolution Owner *</Label>
                    <select
                      value={actionResolutionOwner}
                      onChange={e => {
                        setActionResolutionOwner(e.target.value)
                        const emp = employees.find((em: any) => String(em.id) === e.target.value)
                        setActionResolutionOwnerName(emp ? `${emp.first_name || ''} ${emp.last_name || ''}`.trim() + (emp.email ? ` (${emp.email})` : '') : '')
                      }}
                      style={{ width: '100%', padding: '10px 14px', borderRadius: 8, border: '1px solid #e2e8f0', fontSize: '0.875rem', color: '#334155', background: '#fff' }}
                    >
                      <option value="">-- Select Resolution Owner --</option>
                      {employees.map((emp: any) => (
                        <option key={emp.id} value={emp.id}>
                          {`${emp.first_name || ''} ${emp.last_name || ''}`.trim()}{emp.email ? ` (${emp.email})` : ''}
                        </option>
                      ))}
                    </select>
                  </div>
                )}

                {/* Comments */}
                <div>
                  <Label style={{ marginBottom: 6, display: 'block', fontWeight: 600, fontSize: '0.813rem' }}>
                    Comments {actionType === 'reject' ? '*' : '(optional)'}
                  </Label>
                  <Textarea
                    value={actionComments}
                    onChange={e => setActionComments(e.target.value)}
                    placeholder={`Enter your comments for ${actionType === 'approve' ? 'approval' : actionType === 'reject' ? 'rejection reason' : actionType === 'implement' ? 'implementation notes' : 'assignment'}...`}
                    style={{ minHeight: 100 }}
                  />
                </div>
              </div>
            )}
          </div>
          <DialogFooter>
            <Button variant="secondary" onClick={() => setActionOpen(false)} disabled={actionSubmitting}>
              Cancel
            </Button>
            {actionType === 'approve' && (
              <Button variant="success" onClick={submitAction} disabled={actionSubmitting} style={{ gap: 6 }}>
                {actionSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <CheckCircle size={14} />}
                Approve
              </Button>
            )}
            {actionType === 'reject' && (
              <Button variant="destructive" onClick={submitAction} disabled={actionSubmitting || !actionComments.trim()} style={{ gap: 6 }}>
                {actionSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <XCircle size={14} />}
                Reject
              </Button>
            )}
            {actionType === 'implement' && (
              <Button variant="success" onClick={submitAction} disabled={actionSubmitting} style={{ gap: 6 }}>
                {actionSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <CheckCheck size={14} />}
                Mark Implemented
              </Button>
            )}
            {actionType === 'assign_resolution_owner' && (
              <Button onClick={submitAction} disabled={actionSubmitting || !actionResolutionOwner} style={{ gap: 6, background: '#f59e0b', borderColor: '#f59e0b', color: '#fff' }}>
                {actionSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <UserPlus size={14} />}
                Assign Owner
              </Button>
            )}
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}