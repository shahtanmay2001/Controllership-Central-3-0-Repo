import { useEffect, useState, useCallback } from 'react'
import { api } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter,
} from '@/components/ui/dialog'
import {
  ArrowLeftRight, Users, UserCheck, GraduationCap, CheckCircle, FileSignature,
  Loader2, ChevronLeft, ChevronRight, Eye, RotateCcw, FileSpreadsheet, Filter,
  Check, X, Plus, Send, Bug, AlertCircle, Save, Pause, Circle, Database
} from 'lucide-react'
import { toast } from 'sonner'
import * as XLSX from 'xlsx'

/* ══════════════════════════════════════════════════════════════
   BADGE COMPONENTS
══════════════════════════════════════════════════════════════ */

function PhaseStatusBadge({ status }: { status: string | null }) {
  if (!status) status = 'Not Started'
  const styles: Record<string, { bg: string; color: string; border: string }> = {
    'Not Started': { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' },
    'In Progress': { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
    'On Hold': { bg: '#ffedd5', color: '#9a3412', border: '#fdba74' },
    'Completed': { bg: '#ecfdf5', color: '#065f46', border: '#6ee7b7' },
    'Blocked': { bg: '#fef2f2', color: '#991b1b', border: '#fecaca' },
  }
  const s = styles[status] || styles['Not Started']
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', padding: '3px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: s.bg, color: s.color, border: `1px solid ${s.border}` }}>
      {status}
    </span>
  )
}

function SOPStatusBadge({ status }: { status: string | null }) {
  if (!status) status = 'Not Started'
  const styles: Record<string, { bg: string; color: string; border: string }> = {
    'Not Started': { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' },
    'Submitted': { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
    'In Progress': { bg: '#eff6ff', color: '#1e40af', border: '#bfdbfe' },
    'Approved': { bg: '#ecfdf5', color: '#065f46', border: '#6ee7b7' },
    'Rejected': { bg: '#fef2f2', color: '#991b1b', border: '#fecaca' },
  }
  const s = styles[status] || styles['Not Started']
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', padding: '3px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: s.bg, color: s.color, border: `1px solid ${s.border}` }}>
      {status}
    </span>
  )
}

function SeverityBadge({ severity }: { severity: string | null }) {
  const s = severity === 'High' 
    ? { bg: '#fef2f2', color: '#991b1b', border: '#fecaca' }
    : { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' }
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', padding: '3px 10px', borderRadius: 9999, fontSize: '0.75rem', fontWeight: 500, background: s.bg, color: s.color, border: `1px solid ${s.border}` }}>
      {severity || 'Low'}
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
   MAIN COMPONENT
══════════════════════════════════════════════════════════════ */

export default function WorkTransitionsPage() {
  // Summary/KPI state
  const [summary, setSummary] = useState<any>({})
  const [regions, setRegions] = useState<string[]>([])

  // Table data
  const [data, setData] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(25)
  const [total, setTotal] = useState(0)

  // Filters (dropdown state = what user sees; appliedFilters = what loadData uses)
  const [regionFilter, setRegionFilter] = useState('')
  const [ctFilter, setCtFilter] = useState('')
  const [guidedFilter, setGuidedFilter] = useState('')
  const [unguidedFilter, setUnguidedFilter] = useState('')
  const [sopFilter, setSopFilter] = useState('')
  const [appliedFilters, setAppliedFilters] = useState({ region: '', ct: '', guided: '', unguided: '', sop: '' })

  // Modal state
  const [modalOpen, setModalOpen] = useState(false)
  const [currentTransition, setCurrentTransition] = useState<any>(null)
  const [activeTab, setActiveTab] = useState<'details' | 'edit' | 'issues'>('details')
  
  // Edit form state
  const [editForm, setEditForm] = useState<any>({})
  const [saving, setSaving] = useState(false)

  // Issues state
  const [issues, setIssues] = useState<any[]>([])
  const [showIssueForm, setShowIssueForm] = useState(false)
  const [issueForm, setIssueForm] = useState<any>({})
  const [submittingIssue, setSubmittingIssue] = useState(false)

  // Export state
  const [exporting, setExporting] = useState(false)

  /* ── Load Summary (KPI + Regions) ── */
  const loadSummary = useCallback(async () => {
    try {
      const res = await api.getWorkTransitionsSummary()
      const data = res?.data || res
      setSummary(data)
      setRegions(data.regions || [])
    } catch (err: any) {
      console.error('Failed to load summary:', err)
    }
  }, [])

  useEffect(() => { loadSummary() }, [loadSummary])

  /* ── Load Data ── */
  const loadData = useCallback(async () => {
    setLoading(true)
    try {
      const params: any = {
        start: (page - 1) * pageSize,
        length: pageSize,
        ...(appliedFilters.region && { region: appliedFilters.region }),
        ...(appliedFilters.ct && { cross_training: appliedFilters.ct }),
        ...(appliedFilters.guided && { guided: appliedFilters.guided }),
        ...(appliedFilters.unguided && { unguided: appliedFilters.unguided }),
        ...(appliedFilters.sop && { sop_status: appliedFilters.sop }),
      }
      const res = await api.getWorkTransitionsDT(params)
      setData(res.data || [])
      setTotal(res.recordsFiltered || res.recordsTotal || 0)
    } catch (err: any) {
      console.error('Load error:', err)
      toast.error('Failed to load work transitions: ' + (err?.message || 'Unknown error'))
    } finally { setLoading(false) }
  }, [page, pageSize, appliedFilters])

  useEffect(() => { loadData() }, [loadData])

  /* ── Apply/Reset Filters ── */
  const applyFilters = () => {
    setAppliedFilters({ region: regionFilter, ct: ctFilter, guided: guidedFilter, unguided: unguidedFilter, sop: sopFilter })
    setPage(1)
  }
  const resetFilters = () => {
    setRegionFilter(''); setCtFilter(''); setGuidedFilter(''); setUnguidedFilter(''); setSopFilter('')
    setAppliedFilters({ region: '', ct: '', guided: '', unguided: '', sop: '' })
    setPage(1)
  }

  /* ── View/Edit Transition ── */
  const viewTransition = async (id: number) => {
    setLoading(true)
    setModalOpen(true)
    try {
      const res = await api.getWorkTransition(id)
      const transition = res?.data || res
      setCurrentTransition(transition)
      setEditForm({
        cross_training_status: transition.cross_training_status || '',
        guided_status: transition.guided_status || '',
        unguided_status: transition.unguided_status || '',
        sop_status: transition.sop_status || '',
        sop_link: transition.sop_link || '',
        to_owner: transition.to_owner || '',
        to_owner_email: transition.to_owner_email || '',
        future_team_owner: transition.future_team_owner || '',
        sprint: transition.sprint || '',
        project_name: transition.project_name || '',
        phase_comments: transition.phase_comments || '',
      })
      // Load issues
      const issuesRes = await api.getWorkTransitionIssues(id)
      setIssues(issuesRes?.data || issuesRes || [])
      setActiveTab('details')
    } catch (err: any) {
      toast.error('Failed to load transition: ' + err.message)
      setModalOpen(false)
    } finally { setLoading(false) }
  }

  const closeModal = () => {
    setModalOpen(false)
    setCurrentTransition(null)
    setShowIssueForm(false)
    setIssueForm({})
  }

  /* ── Save Transition (Edit Form) ── */
  const saveTransition = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!currentTransition) return
    setSaving(true)
    try {
      await api.updateWorkTransition(currentTransition.id, editForm)
      toast.success('Transition updated successfully')
      loadData()
      loadSummary()
      closeModal()
    } catch (err: any) {
      toast.error('Failed to save: ' + err.message)
    } finally { setSaving(false) }
  }

  /* ── SOP Approval/Rejection ── */
  const sopAction = async (action: 'approve' | 'reject') => {
    if (!currentTransition) return
    const comments = prompt(`Enter comments for ${action}:`, '')
    if (comments === null) return
    setLoading(true)
    try {
      await api.sopAction(currentTransition.id, { action, comments })
      toast.success(`SOP ${action}d successfully`)
      loadData()
      loadSummary()
      closeModal()
    } catch (err: any) {
      toast.error(`Failed to ${action}: ` + err.message)
    } finally { setLoading(false) }
  }

  /* ── Submit Issue ── */
  const submitIssue = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!currentTransition) return
    setSubmittingIssue(true)
    try {
      const payload = {
        ...issueForm,
        central_repository_id: currentTransition.central_repository_id,
        activity_details: currentTransition.activity_description,
        project_name: currentTransition.project_name,
        segment: currentTransition.segment,
        region: currentTransition.region,
        trainer_name: currentTransition.from_owner,
        trainee_name: currentTransition.to_owner,
        site: currentTransition.site_name,
        requestor: localStorage.getItem('user_email') || 'user@eaton.com',
      }
      const res = await api.createIssue(payload)
      const issueData = res?.data || res
      toast.success(`Issue ${issueData.issue_number || ''} reported successfully!`)
      setIssueForm({})
      setShowIssueForm(false)
      // Reload issues
      const issuesRes = await api.getWorkTransitionIssues(currentTransition.id)
      setIssues(issuesRes?.data || issuesRes || [])
    } catch (err: any) {
      toast.error('Failed to submit issue: ' + err.message)
    } finally { setSubmittingIssue(false) }
  }

  /* ── Export to Excel ── */
  const handleExport = async () => {
    setExporting(true)
    try {
      const params: any = {
        start: 0,
        length: 99999,
        ...(appliedFilters.region && { region: appliedFilters.region }),
        ...(appliedFilters.ct && { cross_training: appliedFilters.ct }),
        ...(appliedFilters.guided && { guided: appliedFilters.guided }),
        ...(appliedFilters.unguided && { unguided: appliedFilters.unguided }),
        ...(appliedFilters.sop && { sop_status: appliedFilters.sop }),
      }
      const res = await api.getWorkTransitionsDT(params)
      const items = res.data || []
      if (!items.length) { toast.warning('No data to export'); return }
      
      const exportData = items.map((r: any) => ({
        'ID': r.id || '',
        'Line #': r.line_number || '',
        'Activity': r.activity_description || '',
        'Site': r.site_name || '',
        'Region': r.region || '',
        'From Owner': r.from_owner || '',
        'To Owner': r.to_owner || '',
        'Cross Training Status': r.cross_training_status || '',
        'Guided Status': r.guided_status || '',
        'Unguided Status': r.unguided_status || '',
        'SOP Status': r.sop_status || '',
        'Completion %': r.completion_percentage || 0,
      }))
      const ws = XLSX.utils.json_to_sheet(exportData)
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, 'Work_Transitions')
      XLSX.writeFile(wb, `Work_Transitions_${new Date().toISOString().slice(0, 10)}.xlsx`)
      toast.success(`Exported ${items.length} records`)
    } catch (err: any) {
      toast.error('Export failed: ' + err.message)
    } finally { setExporting(false) }
  }

  const totalPages = Math.ceil(total / pageSize)

  /* ══════════════════════════════════════════════════════════════
     RENDER
  ══════════════════════════════════════════════════════════════ */

  return (
    <div>
      {/* ── KPI Summary Cards ── */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: 14, marginBottom: 24 }}>
        {[
          { label: 'Total Transitions', value: summary.total || 0, icon: ArrowLeftRight, color: '#6366f1', bg: '#eef2ff' },
          { label: 'Cross Training', value: summary.cross_training_active || 0, icon: Users, color: '#f59e0b', bg: '#fffbeb' },
          { label: 'Guided Phase', value: summary.guided_active || 0, icon: UserCheck, color: '#14b8a6', bg: '#f0fdfa' },
          { label: 'Unguided Phase', value: summary.unguided_active || 0, icon: GraduationCap, color: '#8b5cf6', bg: '#f5f3ff' },
          { label: 'Completed', value: summary.completed || 0, icon: CheckCircle, color: '#10b981', bg: '#ecfdf5' },
          { label: 'SOP Pending', value: summary.sop_pending || 0, icon: FileSignature, color: '#ef4444', bg: '#fef2f2' },
        ].map((kpi, idx) => {
          const Icon = kpi.icon
          return (
            <div key={idx} style={{ background: '#fff', borderRadius: 10, padding: '16px 14px', border: '1px solid #e2e8f0' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 8 }}>
                <div>
                  <div style={{ fontSize: '0.688rem', fontWeight: 500, color: '#64748b', marginBottom: 4 }}>{kpi.label}</div>
                  <div style={{ fontSize: '1.5rem', fontWeight: 700, color: '#0f172a' }}>{kpi.value.toLocaleString()}</div>
                </div>
                <div style={{ width: 36, height: 36, borderRadius: 8, background: kpi.bg, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Icon size={18} color={kpi.color} />
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* ── Filters Panel ── */}
      <div style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: 10, padding: '16px 20px', marginBottom: 16 }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr 1fr auto', gap: 16, alignItems: 'end' }}>
          <div>
            <label style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', marginBottom: 6, display: 'block' }}>Region</label>
            <select value={regionFilter} onChange={e => setRegionFilter(e.target.value)}
              style={{ width: '100%', padding: '8px 12px', borderRadius: 6, border: '1px solid #e2e8f0', fontSize: '0.813rem', color: '#334155', background: '#fff' }}>
              <option value="">All Regions</option>
              {regions.map(r => <option key={r} value={r}>{r}</option>)}
            </select>
          </div>
          <div>
            <label style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', marginBottom: 6, display: 'block' }}>Cross Training</label>
            <select value={ctFilter} onChange={e => setCtFilter(e.target.value)}
              style={{ width: '100%', padding: '8px 12px', borderRadius: 6, border: '1px solid #e2e8f0', fontSize: '0.813rem', color: '#334155', background: '#fff' }}>
              <option value="">All</option>
              {['Not Started', 'In Progress', 'Completed'].map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div>
            <label style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', marginBottom: 6, display: 'block' }}>Guided</label>
            <select value={guidedFilter} onChange={e => setGuidedFilter(e.target.value)}
              style={{ width: '100%', padding: '8px 12px', borderRadius: 6, border: '1px solid #e2e8f0', fontSize: '0.813rem', color: '#334155', background: '#fff' }}>
              <option value="">All</option>
              {['Not Started', 'In Progress', 'Completed'].map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div>
            <label style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', marginBottom: 6, display: 'block' }}>Unguided</label>
            <select value={unguidedFilter} onChange={e => setUnguidedFilter(e.target.value)}
              style={{ width: '100%', padding: '8px 12px', borderRadius: 6, border: '1px solid #e2e8f0', fontSize: '0.813rem', color: '#334155', background: '#fff' }}>
              <option value="">All</option>
              {['Not Started', 'In Progress', 'Completed'].map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div>
            <label style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', marginBottom: 6, display: 'block' }}>SOP Status</label>
            <select value={sopFilter} onChange={e => setSopFilter(e.target.value)}
              style={{ width: '100%', padding: '8px 12px', borderRadius: 6, border: '1px solid #e2e8f0', fontSize: '0.813rem', color: '#334155', background: '#fff' }}>
              <option value="">All</option>
              {['Not Started', 'Submitted', 'Approved', 'Rejected'].map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div style={{ display: 'flex', gap: 8 }}>
            <Button size="sm" onClick={applyFilters} style={{ gap: 6 }}>
              <Filter size={13} /> Apply
            </Button>
            <Button size="sm" variant="secondary" onClick={resetFilters}>
              <RotateCcw size={13} />
            </Button>
          </div>
        </div>
      </div>

      {/* ── Data Table Card ── */}
      <div style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '0.75rem', overflow: 'hidden' }}>
        {/* Card Header */}
        <div style={{ padding: '14px 24px', borderBottom: '1px solid #f1f5f9', background: '#f8fafc', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <h3 style={{ fontSize: '0.938rem', fontWeight: 600, color: '#0f172a', margin: 0 }}>Work Transitions List</h3>
          <div style={{ display: 'flex', gap: 8 }}>
            <select value={pageSize} onChange={e => { setPageSize(Number(e.target.value)); setPage(1) }}
              style={{ height: 32, padding: '0 10px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.813rem', color: '#334155', background: '#fff' }}>
              {[10, 25, 50, 100].map(s => <option key={s} value={s}>{s}</option>)}
            </select>
            <Button size="sm" variant="success" onClick={handleExport} disabled={exporting} style={{ gap: 6 }}>
              {exporting ? <Loader2 size={13} style={{ animation: 'spin 1s linear infinite' }} /> : <FileSpreadsheet size={13} />}
              Export
            </Button>
          </div>
        </div>

        {/* Table */}
        {loading ? (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '48px 0', gap: 8 }}>
            <Loader2 size={22} style={{ animation: 'spin 1s linear infinite', color: '#7c3aed' }} />
            <span style={{ fontSize: '0.875rem', color: '#64748b' }}>Loading transitions...</span>
          </div>
        ) : (
          <>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead>
                  <tr>
                    {['ID', 'Line#', 'Activity', 'Site', 'Region', 'Owner', 'Cross Training', 'Guided', 'Unguided', 'SOP', 'Completion', 'Actions'].map(h => (
                      <th key={h} style={{ background: '#f8fafc', color: '#475569', fontWeight: 600, fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.04em', padding: '12px 14px', borderBottom: '1px solid #e2e8f0', textAlign: 'left', whiteSpace: 'nowrap' }}>
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.length === 0 ? (
                    <tr>
                      <td colSpan={12} style={{ padding: 48, textAlign: 'center', color: '#94a3b8', fontSize: '0.875rem' }}>No transitions found</td>
                    </tr>
                  ) : data.map((row: any) => (
                    <tr key={row.id} style={{ transition: 'background 0.1s' }} onMouseEnter={e => e.currentTarget.style.background = '#f8fafc'} onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                      <td style={{ padding: '11px 14px', fontSize: '0.75rem', color: '#94a3b8', borderBottom: '1px solid #f1f5f9', fontFamily: 'monospace' }}>{row.id}</td>
                      <td style={{ padding: '11px 14px', fontSize: '0.813rem', color: '#334155', borderBottom: '1px solid #f1f5f9', fontWeight: 500 }}>{row.line_number || '-'}</td>
                      <td style={{ padding: '11px 14px', fontSize: '0.813rem', color: '#0f172a', borderBottom: '1px solid #f1f5f9', maxWidth: 200 }}>{truncateText(row.activity_description, 40)}</td>
                      <td style={{ padding: '11px 14px', fontSize: '0.813rem', color: '#334155', borderBottom: '1px solid #f1f5f9' }}>{row.site_name || '-'}</td>
                      <td style={{ padding: '11px 14px', fontSize: '0.813rem', color: '#334155', borderBottom: '1px solid #f1f5f9' }}>{row.region || '-'}</td>
                      <td style={{ padding: '11px 14px', fontSize: '0.813rem', color: '#334155', borderBottom: '1px solid #f1f5f9', maxWidth: 120 }}>{truncateText(row.from_owner, 15)}</td>
                      <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}><PhaseStatusBadge status={row.cross_training_status} /></td>
                      <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}><PhaseStatusBadge status={row.guided_status} /></td>
                      <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}><PhaseStatusBadge status={row.unguided_status} /></td>
                      <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}><SOPStatusBadge status={row.sop_status} /></td>
                      <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                          <div style={{ flex: 1, height: 6, background: '#e2e8f0', borderRadius: 3, overflow: 'hidden' }}>
                            <div style={{ width: `${row.completion_percentage || 0}%`, height: '100%', background: '#8b5cf6', transition: 'width 0.3s' }} />
                          </div>
                          <span style={{ fontSize: '0.688rem', color: '#94a3b8', fontWeight: 500, minWidth: 32 }}>{row.completion_percentage || 0}%</span>
                        </div>
                      </td>
                      <td style={{ padding: '11px 14px', borderBottom: '1px solid #f1f5f9' }}>
                        <button onClick={() => viewTransition(row.id)}
                          style={{ display: 'inline-flex', alignItems: 'center', justifyContent: 'center', width: 32, height: 32, borderRadius: 6, background: '#7c3aed', color: '#fff', border: 'none', cursor: 'pointer', transition: 'all 0.15s' }}
                          onMouseEnter={e => e.currentTarget.style.background = '#6d28d9'}
                          onMouseLeave={e => e.currentTarget.style.background = '#7c3aed'}
                          title="View/Edit">
                          <Eye size={14} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '14px 20px', borderTop: '1px solid #f1f5f9' }}>
              <span style={{ fontSize: '0.813rem', color: '#64748b' }}>
                {total > 0 ? `Showing ${(page - 1) * pageSize + 1} to ${Math.min(page * pageSize, total)} of ${total.toLocaleString()} transitions` : 'No transitions found'}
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
          VIEW / EDIT MODAL  (3-tab interface)
      ══════════════════════════════════════════════════════════ */}
      <Dialog open={modalOpen} onOpenChange={open => { if (!open) closeModal() }}>
        <DialogContent size="xl">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <ArrowLeftRight size={18} color="#7c3aed" />
              {currentTransition
                ? `Transition #${currentTransition.id} - ${currentTransition.line_number || 'N/A'}`
                : 'Loading…'}
            </DialogTitle>
          </DialogHeader>

          {currentTransition ? (
            <div style={{ padding: '0 24px 20px', maxHeight: '72vh', overflowY: 'auto' }}>

              {/* ── Phase Tracker ── */}
              <div style={{ marginBottom: 20, padding: '14px 20px', background: '#f8fafc', borderRadius: 10, border: '1px solid #e2e8f0' }}>
                <div style={{ display: 'flex', alignItems: 'flex-start', gap: 0 }}>
                  {[
                    { label: 'Cross Training', status: currentTransition.cross_training_status || 'Not Started' },
                    { label: 'Guided', status: currentTransition.guided_status || 'Not Started' },
                    { label: 'Unguided', status: currentTransition.unguided_status || 'Not Started' },
                  ].map((phase, idx) => {
                    const getCircleStyle = (s: string) => {
                      if (s === 'Completed')   return { border: '#22c55e', bg: '#ecfdf5', color: '#065f46' }
                      if (s === 'In Progress') return { border: '#f59e0b', bg: '#fffbeb', color: '#92400e' }
                      if (s === 'Blocked')     return { border: '#ef4444', bg: '#fef2f2', color: '#991b1b' }
                      if (s === 'On Hold')     return { border: '#f97316', bg: '#ffedd5', color: '#9a3412' }
                      return { border: '#e2e8f0', bg: '#f8fafc', color: '#475569' }
                    }
                    const getIcon = (s: string) => {
                      if (s === 'Completed')   return <Check size={13} />
                      if (s === 'In Progress') return <Loader2 size={13} style={{ animation: 'spin 1s linear infinite' }} />
                      if (s === 'Blocked' || s === 'On Hold') return <Pause size={13} />
                      return <Circle size={13} />
                    }
                    const c = getCircleStyle(phase.status)
                    const prevDone = idx > 0 && [
                      currentTransition.cross_training_status,
                      currentTransition.guided_status,
                    ][idx - 1] === 'Completed'

                    return (
                      <div key={idx} style={{ display: 'flex', flex: 1, alignItems: 'center' }}>
                        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', flex: 1 }}>
                          <div style={{ width: 32, height: 32, borderRadius: '50%', border: `2px solid ${c.border}`, background: c.bg, display: 'flex', alignItems: 'center', justifyContent: 'center', color: c.color }}>
                            {getIcon(phase.status)}
                          </div>
                          <div style={{ fontSize: '0.688rem', color: '#64748b', marginTop: 4, textAlign: 'center', whiteSpace: 'nowrap' }}>{phase.label}<br /><span style={{ fontSize: '0.625rem', color: '#94a3b8' }}>{phase.status}</span></div>
                        </div>
                        {idx < 2 && (
                          <div style={{ width: 40, height: 2, background: prevDone ? '#22c55e' : '#e2e8f0', marginBottom: 18, flexShrink: 0 }} />
                        )}
                      </div>
                    )
                  })}
                </div>
              </div>

              {/* ── Tab Bar ── */}
              <div style={{ display: 'flex', borderBottom: '1px solid #e2e8f0', marginBottom: 20, background: '#f8fafc', padding: '4px 4px 0', borderRadius: '10px 10px 0 0' }}>
                {([
                  { key: 'details', label: 'Details',     icon: <Database size={14} /> },
                  { key: 'edit',    label: 'Edit Phases', icon: <Save size={14} /> },
                  { key: 'issues',  label: 'Issues',      icon: <Bug size={14} /> },
                ] as const).map(tab => (
                  <button key={tab.key} onClick={() => setActiveTab(tab.key)}
                    style={{
                      padding: '10px 18px', cursor: 'pointer', border: 'none',
                      borderBottom: `2px solid ${activeTab === tab.key ? '#7c3aed' : 'transparent'}`,
                      color: activeTab === tab.key ? '#7c3aed' : '#64748b',
                      fontSize: '0.813rem', fontWeight: 500,
                      borderRadius: '8px 8px 0 0', marginBottom: -1,
                      background: activeTab === tab.key ? '#fff' : 'transparent',
                      display: 'flex', alignItems: 'center', gap: 6,
                    }}>
                    {tab.icon}{tab.label}
                  </button>
                ))}
              </div>

              {/* ════════════ TAB 1: DETAILS ════════════ */}
              {activeTab === 'details' && (
                <div>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '14px 24px' }}>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>Line Number</div>
                      <div style={{ fontSize: '0.875rem', color: '#0f172a', fontWeight: 600 }}>{currentTransition.line_number || '-'}</div>
                    </div>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>Completion %</div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                        <div style={{ flex: 1, height: 6, background: '#e2e8f0', borderRadius: 3, overflow: 'hidden' }}>
                          <div style={{ width: `${currentTransition.completion_percentage || 0}%`, height: '100%', background: '#8b5cf6' }} />
                        </div>
                        <span style={{ fontSize: '0.813rem', fontWeight: 600, color: '#7c3aed' }}>{currentTransition.completion_percentage || 0}%</span>
                      </div>
                    </div>
                    <div style={{ gridColumn: '1 / -1' }}>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>Activity</div>
                      <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{currentTransition.activity_description || '-'}</div>
                    </div>
                    {[
                      { label: 'Site',        value: currentTransition.site_name },
                      { label: 'Region',      value: currentTransition.region },
                      { label: 'Segment',     value: currentTransition.segment },
                      { label: 'Process',     value: currentTransition.process },
                      { label: 'Sub-Process', value: currentTransition.subprocess },
                    ].map((f, i) => (
                      <div key={i}>
                        <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>{f.label}</div>
                        <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{f.value || '-'}</div>
                      </div>
                    ))}
                  </div>

                  <div style={{ height: 1, background: '#e2e8f0', margin: '16px 0' }} />

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '14px 24px' }}>
                    {[
                      { label: 'Current Owner (From)', value: currentTransition.from_owner },
                      { label: 'Future Owner (To)',    value: currentTransition.to_owner },
                      { label: 'Current Team',         value: currentTransition.current_team_owner },
                      { label: 'Future Team',          value: currentTransition.future_team_owner },
                    ].map((f, i) => (
                      <div key={i}>
                        <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>{f.label}</div>
                        <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{f.value || '-'}</div>
                      </div>
                    ))}
                  </div>

                  <div style={{ height: 1, background: '#e2e8f0', margin: '16px 0' }} />

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '14px 24px' }}>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>SOP Status</div>
                      <SOPStatusBadge status={currentTransition.sop_status} />
                    </div>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>SOP Link</div>
                      {currentTransition.sop_link
                        ? <a href={currentTransition.sop_link} target="_blank" rel="noreferrer" style={{ fontSize: '0.875rem', color: '#2563eb', textDecoration: 'underline' }}>{currentTransition.sop_link}</a>
                        : <span style={{ fontSize: '0.875rem', color: '#94a3b8' }}>-</span>}
                    </div>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>Sprint</div>
                      <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{currentTransition.sprint || '-'}</div>
                    </div>
                    <div>
                      <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 4 }}>Project</div>
                      <div style={{ fontSize: '0.875rem', color: '#0f172a' }}>{currentTransition.project_name || '-'}</div>
                    </div>
                  </div>

                  <div style={{ height: 1, background: '#e2e8f0', margin: '16px 0' }} />
                  <div>
                    <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', marginBottom: 6 }}>Comments / Notes</div>
                    <p style={{ marginTop: 6, color: '#334155', fontSize: '0.875rem', lineHeight: 1.6 }}>
                      {currentTransition.phase_comments || 'No comments'}
                    </p>
                  </div>

                  {(currentTransition.sop_status === 'Submitted' || currentTransition.sop_status === 'In Progress') && (
                    <div style={{ marginTop: 20, padding: 16, background: '#fffbeb', border: '1px solid #fcd34d', borderRadius: 10 }}>
                      <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: '#92400e', margin: '0 0 12px', display: 'flex', alignItems: 'center', gap: 8 }}>
                        <AlertCircle size={16} color="#f59e0b" /> SOP Approval Required
                      </h4>
                      <div style={{ display: 'flex', gap: 10 }}>
                        <button onClick={() => sopAction('approve')}
                          style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '8px 16px', borderRadius: 8, background: '#22c55e', color: '#fff', border: 'none', cursor: 'pointer', fontSize: '0.875rem', fontWeight: 500 }}>
                          <Check size={14} /> Approve SOP
                        </button>
                        <button onClick={() => sopAction('reject')}
                          style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '8px 16px', borderRadius: 8, background: '#ef4444', color: '#fff', border: 'none', cursor: 'pointer', fontSize: '0.875rem', fontWeight: 500 }}>
                          <X size={14} /> Reject SOP
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* ════════════ TAB 2: EDIT PHASES ════════════ */}
              {activeTab === 'edit' && (
                <form onSubmit={saveTransition}>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 16 }}>
                    {[
                      { label: 'Cross Training Status', key: 'cross_training_status', opts: ['Not Started', 'In Progress', 'On Hold', 'Completed', 'Blocked'] },
                      { label: 'Guided Phase Status',   key: 'guided_status',         opts: ['Not Started', 'In Progress', 'On Hold', 'Completed', 'Blocked'] },
                      { label: 'Unguided Phase Status', key: 'unguided_status',       opts: ['Not Started', 'In Progress', 'On Hold', 'Completed', 'Blocked'] },
                      { label: 'SOP Status',            key: 'sop_status',            opts: ['Not Started', 'Submitted', 'In Progress', 'Approved', 'Rejected'] },
                    ].map(f => (
                      <div key={f.key}>
                        <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 6 }}>{f.label}</label>
                        <select value={editForm[f.key] || ''} onChange={e => setEditForm({ ...editForm, [f.key]: e.target.value })}
                          style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }}>
                          {f.opts.map(o => <option key={o} value={o}>{o}</option>)}
                        </select>
                      </div>
                    ))}

                    <div style={{ gridColumn: '1 / -1' }}>
                      <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 6 }}>SOP Link</label>
                      <input type="url" placeholder="https://..." value={editForm.sop_link || ''}
                        onChange={e => setEditForm({ ...editForm, sop_link: e.target.value })}
                        style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }} />
                    </div>

                    <div>
                      <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 6 }}>Future Owner</label>
                      <input type="text" value={editForm.to_owner || ''} onChange={e => setEditForm({ ...editForm, to_owner: e.target.value })}
                        style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }} />
                    </div>
                    <div>
                      <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 6 }}>Future Owner Email</label>
                      <input type="email" value={editForm.to_owner_email || ''} onChange={e => setEditForm({ ...editForm, to_owner_email: e.target.value })}
                        style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }} />
                    </div>
                    <div>
                      <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 6 }}>Future Team</label>
                      <input type="text" value={editForm.future_team_owner || ''} onChange={e => setEditForm({ ...editForm, future_team_owner: e.target.value })}
                        style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }} />
                    </div>
                    <div>
                      <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 6 }}>Sprint</label>
                      <input type="text" value={editForm.sprint || ''} onChange={e => setEditForm({ ...editForm, sprint: e.target.value })}
                        style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }} />
                    </div>

                    <div style={{ gridColumn: '1 / -1' }}>
                      <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 6 }}>Project Name</label>
                      <input type="text" value={editForm.project_name || ''} onChange={e => setEditForm({ ...editForm, project_name: e.target.value })}
                        style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }} />
                    </div>
                    <div style={{ gridColumn: '1 / -1' }}>
                      <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.03em', marginBottom: 6 }}>Comments / Notes</label>
                      <Textarea rows={3} value={editForm.phase_comments || ''} onChange={e => setEditForm({ ...editForm, phase_comments: e.target.value })}
                        style={{ width: '100%', minHeight: 80, padding: '10px 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff', fontFamily: 'inherit', resize: 'vertical' }} />
                    </div>

                    <div style={{ gridColumn: '1 / -1', display: 'flex', justifyContent: 'flex-end' }}>
                      <button type="submit" disabled={saving}
                        style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '9px 20px', borderRadius: 8, background: '#7c3aed', color: '#fff', border: 'none', cursor: saving ? 'not-allowed' : 'pointer', fontSize: '0.875rem', fontWeight: 500, opacity: saving ? 0.7 : 1 }}>
                        {saving ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Save size={14} />}
                        Save Changes
                      </button>
                    </div>
                  </div>
                </form>
              )}

              {/* ════════════ TAB 3: ISSUES ════════════ */}
              {activeTab === 'issues' && (
                <div>
                  <div style={{ marginBottom: 16 }}>
                    <button onClick={() => setShowIssueForm(v => !v)}
                      style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '7px 14px', borderRadius: 8, background: '#7c3aed', color: '#fff', border: 'none', cursor: 'pointer', fontSize: '0.813rem', fontWeight: 500 }}>
                      <Plus size={14} /> Report Issue
                    </button>
                  </div>

                  {showIssueForm && (
                    <form onSubmit={submitIssue}
                      style={{ marginBottom: 20, padding: 16, background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 10 }}>
                      <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: '#0f172a', margin: '0 0 14px' }}><AlertCircle size={14} color="#7c3aed" /> Report Issue for this Activity</h4>
                      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 14 }}>

                        <div>
                          <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', marginBottom: 6 }}>
                            Issue Type <span style={{ color: '#ef4444' }}>*</span>
                          </label>
                          <select required value={issueForm.issue_type || ''}
                            onChange={e => setIssueForm({ ...issueForm, issue_type: e.target.value })}
                            style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }}>
                            <option value="">Select Issue Type</option>
                            {[
                              'Activity Deferred',
                              'Activity No Longer Needed',
                              'Activity Not Performed to Expectation',
                              'Activity Reassignment',
                              'Duplicate',
                              'Prioritization (Level Load) issue',
                              'Resource Availability',
                              'SOP/Process Issues',
                            ].map(t => <option key={t} value={t}>{t}</option>)}
                          </select>
                        </div>

                        <div>
                          <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', marginBottom: 6 }}>Activity Phase</label>
                          <select value={issueForm.activity_phase || ''}
                            onChange={e => setIssueForm({ ...issueForm, activity_phase: e.target.value })}
                            style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }}>
                            <option value="">Select Phase</option>
                            <option value="Guided">Guided</option>
                            <option value="SOP Hand Off/Observation">SOP Hand Off/Observation</option>
                          </select>
                        </div>

                        <div>
                          <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', marginBottom: 6 }}>
                            Severity <span style={{ color: '#ef4444' }}>*</span>
                          </label>
                          <select required value={issueForm.severity || ''}
                            onChange={e => setIssueForm({ ...issueForm, severity: e.target.value })}
                            style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff' }}>
                            <option value="">Select Severity</option>
                            <option value="High">High</option>
                            <option value="Low">Low</option>
                          </select>
                        </div>

                        <div>
                          <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', marginBottom: 6 }}>Site</label>
                          <input type="text" readOnly value={currentTransition.site_name || ''}
                            style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#64748b', background: '#f1f5f9' }} />
                        </div>

                        <div style={{ gridColumn: '1 / -1' }}>
                          <label style={{ display: 'block', fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', marginBottom: 6 }}>
                            Issue Description <span style={{ color: '#ef4444' }}>*</span>
                          </label>
                          <Textarea required rows={3} placeholder="Describe the issue in detail…"
                            value={issueForm.issue_description || ''}
                            onChange={e => setIssueForm({ ...issueForm, issue_description: e.target.value })}
                            style={{ width: '100%', minHeight: 80, padding: '10px 12px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: '0.813rem', color: '#0f172a', background: '#fff', fontFamily: 'inherit', resize: 'vertical' }} />
                        </div>
                      </div>

                      <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end', marginTop: 14 }}>
                        <button type="button" onClick={() => { setShowIssueForm(false); setIssueForm({}) }}
                          style={{ padding: '7px 16px', borderRadius: 8, background: '#f1f5f9', color: '#475569', border: '1px solid #e2e8f0', cursor: 'pointer', fontSize: '0.813rem', fontWeight: 500 }}>
                          Cancel
                        </button>
                        <button type="submit" disabled={submittingIssue}
                          style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '7px 16px', borderRadius: 8, background: '#7c3aed', color: '#fff', border: 'none', cursor: submittingIssue ? 'not-allowed' : 'pointer', fontSize: '0.813rem', fontWeight: 500, opacity: submittingIssue ? 0.7 : 1 }}>
                          {submittingIssue ? <Loader2 size={13} style={{ animation: 'spin 1s linear infinite' }} /> : <Send size={13} />}
                          Submit Issue
                        </button>
                      </div>
                    </form>
                  )}

                  {issues.length === 0 ? (
                    <div style={{ padding: 24, textAlign: 'center', color: '#94a3b8', fontSize: '0.875rem' }}>
                      No issues reported for this transition.
                    </div>
                  ) : (
                    <div>
                      {issues.map((issue: any) => (
                        <div key={issue.id}
                          style={{ padding: '14px 16px', border: '1px solid #e2e8f0', borderRadius: 10, marginBottom: 10, background: '#fff', transition: 'all 0.15s', cursor: 'default' }}
                          onMouseEnter={e => { e.currentTarget.style.background = '#f8fafc'; e.currentTarget.style.borderColor = '#cbd5e1' }}
                          onMouseLeave={e => { e.currentTarget.style.background = '#fff'; e.currentTarget.style.borderColor = '#e2e8f0' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                            <div style={{ fontWeight: 600, color: '#0f172a', fontSize: '0.813rem', display: 'flex', alignItems: 'center', gap: 6 }}>
                              <Bug size={13} color="#64748b" /> {issue.issue_type}
                            </div>
                            <SeverityBadge severity={issue.severity} />
                          </div>
                          <div style={{ fontSize: '0.813rem', color: '#64748b', lineHeight: 1.5, marginBottom: 8 }}>{issue.issue_description}</div>
                          <div style={{ fontSize: '0.688rem', color: '#94a3b8', display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                            <span>Status: <strong>{issue.issue_status || issue.status || 'Open'}</strong></span>
                            <span>•</span>
                            <span>By: {issue.requestor_name || issue.requestor || 'Unknown'}</span>
                            <span>•</span>
                            <span>{formatDate(issue.created_at)}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

            </div>
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 48, gap: 10 }}>
              <Loader2 size={22} style={{ animation: 'spin 1s linear infinite', color: '#7c3aed' }} />
              <span style={{ fontSize: '0.875rem', color: '#64748b' }}>Loading transition details…</span>
            </div>
          )}

          <DialogFooter>
            <button onClick={closeModal}
              style={{ padding: '8px 20px', borderRadius: 8, background: '#f1f5f9', color: '#475569', border: '1px solid #e2e8f0', cursor: 'pointer', fontSize: '0.875rem', fontWeight: 500 }}>
              Close
            </button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

    </div>
  )
}
