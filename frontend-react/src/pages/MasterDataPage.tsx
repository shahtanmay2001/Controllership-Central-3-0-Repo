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
  Users, Building2, FolderOpen, Shield, ArrowLeftRight,
  Plus, FileSpreadsheet, Download, Upload, Eye, Pencil, Trash2,
  MoreHorizontal, ChevronDown, ChevronLeft, ChevronRight,
  Loader2, Inbox, ArrowRight, X, Database, AlertTriangle,
  CheckCircle, XCircle, Info,
} from 'lucide-react'
import { toast } from 'sonner'
import * as XLSX from 'xlsx'

/* --------------------------------------------------------------
   ENTITY CONFIGURATION
-------------------------------------------------------------- */

type EntityKey = 'employees' | 'sites' | 'projects' | 'controls' | 'work-transitions'

interface EntityConfig {
  label: string
  icon: React.FC<any>
  iconColor: string
  columns: { data: string; title: string }[]
  fields: string[]
  idField: string
  apiEndpoint: string
  requestCategory: string
}

const ENTITY_CONFIG: Record<EntityKey, EntityConfig> = {
  employees: {
    label: 'Employees',
    icon: Users,
    iconColor: '#10b981',
    columns: [
      { data: 'employee_number', title: 'Employee #' },
      { data: 'employee_name', title: 'Name' },
      { data: 'employee_email', title: 'Email' },
      { data: 'user_type', title: 'User Type' },
      { data: 'location', title: 'Location' },
    ],
    fields: ['employee_number', 'employee_name', 'employee_email', 'user_type', 'location', 'manager_email'],
    idField: 'employee_number',
    apiEndpoint: '/employees',
    requestCategory: 'employee',
  },
  sites: {
    label: 'Sites',
    icon: Building2,
    iconColor: '#6366f1',
    columns: [
      { data: 'site_code', title: 'Site Code' },
      { data: 'site_name', title: 'Site Name' },
      { data: 'region', title: 'Region' },
      { data: 'segment', title: 'Segment' },
      { data: 'site_controller_email', title: 'Controller' },
    ],
    fields: ['site_code', 'site_name', 'site', 'sector', 'segment', 'division', 'region', 'zone', 'country', 'location', 'controller_id', 'controller_name', 'site_controller_email', 'tm_email', 'pm_email'],
    idField: 'site_code',
    apiEndpoint: '/sites',
    requestCategory: 'site',
  },
  projects: {
    label: 'Projects',
    icon: FolderOpen,
    iconColor: '#f59e0b',
    columns: [
      { data: 'project_code', title: 'Project Code' },
      { data: 'project_name', title: 'Project Name' },
      { data: 'status', title: 'Status' },
      { data: 'start_date', title: 'Start Date' },
      { data: 'target_end_date', title: 'Target End' },
    ],
    fields: ['project_code', 'project_name', 'project_description', 'project_type', 'project_manager_email', 'sponsor_email', 'start_date', 'target_end_date', 'status', 'project_location', 'transition_manager'],
    idField: 'project_code',
    apiEndpoint: '/projects',
    requestCategory: 'project',
  },
  controls: {
    label: 'Controls',
    icon: Shield,
    iconColor: '#ef4444',
    columns: [
      { data: 'control_number', title: 'Control #' },
      { data: 'control_name', title: 'Control Name' },
      { data: 'control_type', title: 'Type' },
      { data: 'frequency', title: 'Frequency' },
    ],
    fields: ['control_number', 'control_name', 'control_description', 'control_type', 'control_category', 'frequency', 'control_owner_email', 'process', 'north_star_ownership', 'arcs_related'],
    idField: 'control_number',
    apiEndpoint: '/controls',
    requestCategory: 'control',
  },
  'work-transitions': {
    label: 'Work Transitions',
    icon: ArrowLeftRight,
    iconColor: '#8b5cf6',
    columns: [
      { data: 'line_number', title: 'Line #' },
      { data: 'phase', title: 'Phase' },
      { data: 'phase_status', title: 'Status' },
      { data: 'to_owner', title: 'To Owner' },
      { data: 'site_name', title: 'Site' },
    ],
    fields: ['line_number', 'phase', 'phase_status', 'transition_type', 'from_owner', 'to_owner', 'site_code', 'site_name', 'region', 'segment', 'process', 'subprocess', 'frequency', 'project_name', 'sprint'],
    idField: 'line_number',
    apiEndpoint: '/master-data/work-transitions',
    requestCategory: 'wt',
  },
}

const FIELD_DROPDOWN_OPTIONS: Record<string, string[]> = {
  user_type: ['User', 'Super User'],
  control_type: ['Preventive'],
  control_category: ['GCC', 'HR', 'INV', 'OTC', 'PPE', 'PTP', 'RTR'],
  frequency: ['Annual', 'Daily/Weekly/Monthly/Quarterly', 'Monthly', 'Monthly/Quarterly (Depends on Risk Rating)', 'On Demand', 'Quarterly', 'Quinquennial'],
  arcs_related: ['ARCS', 'NON ARCS'],
  status: ['Active', 'Completed', 'On Hold'],
  phase: ['Cross Training', 'Guided Phase'],
  phase_status: ['In Progress', 'Not Started'],
  transition_type: ['New'],
  region: ['Africa', 'Asia Pac', 'Europe', 'Middle East', 'N/A', 'North America', 'South America'],
  sector: ['INDUSTRIAL_SECTOR', 'ELECTRICAL_SECTOR', 'CORPORATE'],
  segment: ['MGNA', 'AEROSPACE', 'ES AMERICAS PCS', 'ES AMERICAS ARS', 'ES AMERICAS ESS', 'ESA HQ', 'GEIS', 'CORPORATE', 'ELECTRICAL GLOBAL', 'VEHICLE', 'eMOBILITY', 'N/A', 'ELECTRICAL AMERICAS', 'ES AMERICAS', 'HYDRAULICS'],
  zone: ['N/A', 'Northwest Zone', 'Central Zone -PL/CZ', 'Southwest Zone', 'Central Zone', 'Southeast Zone', 'META Zone'],
}

/* --------------------------------------------------------------
   STATUS BADGE
-------------------------------------------------------------- */

const badgeStyles: Record<string, { bg: string; color: string; border: string }> = {
  Active: { bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  Completed: { bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  'In Progress': { bg: '#f0f9ff', color: '#0369a1', border: '#7dd3fc' },
  'Not Started': { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' },
  'On Hold': { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
  Inactive: { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' },
}

function StatusBadge({ status }: { status: string | null }) {
  if (!status) return <span style={{ color: '#94a3b8' }}>-</span>
  const s = badgeStyles[status] || { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' }
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center', padding: '4px 10px', borderRadius: 9999,
      fontSize: '0.75rem', fontWeight: 500, background: s.bg, color: s.color, border: `1px solid ${s.border}`,
    }}>{status}</span>
  )
}

function fieldLabel(key: string) {
  return key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
}

/* --------------------------------------------------------------
   MAIN COMPONENT
-------------------------------------------------------------- */

export default function MasterDataPage() {
  const [currentEntity, setCurrentEntity] = useState<EntityKey>('employees')
  const [data, setData] = useState<any[]>([])
  const [counts, setCounts] = useState<Record<EntityKey, number>>({ employees: 0, sites: 0, projects: 0, controls: 0, 'work-transitions': 0 })
  const [loading, setLoading] = useState(false)
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(50)

  // Row actions dropdown
  const [openMenuId, setOpenMenuId] = useState<number | null>(null)

  // View modal
  const [viewOpen, setViewOpen] = useState(false)
  const [viewRecord, setViewRecord] = useState<any>(null)

  // Request Update modal
  const [updateOpen, setUpdateOpen] = useState(false)
  const [updateRecord, setUpdateRecord] = useState<any>(null)
  const [updatePriority, setUpdatePriority] = useState('Normal')
  const [updateSelectedFields, setUpdateSelectedFields] = useState<string[]>([])
  const [updateFieldValues, setUpdateFieldValues] = useState<Record<string, { current: string; expected: string }>>({})
  const [updateReason, setUpdateReason] = useState('')
  const [updateFile, setUpdateFile] = useState<File | null>(null)
  const [updateSubmitting, setUpdateSubmitting] = useState(false)

  // Add New modal
  const [addOpen, setAddOpen] = useState(false)
  const [addPriority, setAddPriority] = useState('Normal')
  const [addFieldValues, setAddFieldValues] = useState<Record<string, string>>({})
  const [addJustification, setAddJustification] = useState('')
  const [addFile, setAddFile] = useState<File | null>(null)
  const [addSubmitting, setAddSubmitting] = useState(false)

  // Delete modal
  const [deleteOpen, setDeleteOpen] = useState(false)
  const [deleteRecord, setDeleteRecord] = useState<any>(null)
  const [deleteReason, setDeleteReason] = useState('')
  const [deleteFile, setDeleteFile] = useState<File | null>(null)
  const [deleteSubmitting, setDeleteSubmitting] = useState(false)

  // Bulk modal
  const [bulkOpen, setBulkOpen] = useState(false)
  const [bulkOperation, setBulkOperation] = useState('update')
  const [bulkPriority, setBulkPriority] = useState('Normal')
  const [bulkFile, setBulkFile] = useState<File | null>(null)
  const [bulkReason, setBulkReason] = useState('')
  const [bulkPreview, setBulkPreview] = useState<string[][] | null>(null)
  const [bulkValidation, setBulkValidation] = useState<{ valid: boolean; message: string; errors?: string[]; warnings?: string[]; row_count?: number; columns_found?: string[]; operation?: string } | null>(null)
  const [bulkValidating, setBulkValidating] = useState(false)
  const [bulkSubmitting, setBulkSubmitting] = useState(false)
  const bulkFileInputRef = useRef<HTMLInputElement>(null)

  // Exporting
  const [exporting, setExporting] = useState(false)

  const config = ENTITY_CONFIG[currentEntity]

  /* -- Load entity data -- */
  const loadData = useCallback(async () => {
    setLoading(true)
    try {
      const res = await api.request(`${config.apiEndpoint}?page=1&page_size=5000`)
      let items: any[] = []
      if (res.success !== false) {
        if (res.data && Array.isArray(res.data.items)) items = res.data.items
        else if (Array.isArray(res.data)) items = res.data
        else if (Array.isArray(res)) items = res
      }
      setData(items)
    } catch (err: any) {
      toast.error('Failed to load data: ' + err.message)
    } finally { setLoading(false) }
  }, [config.apiEndpoint])

  useEffect(() => { loadData() }, [loadData])

  /* -- Load counts -- */
  useEffect(() => {
    const loadCounts = async () => {
      const entities: EntityKey[] = ['employees', 'sites', 'projects', 'controls', 'work-transitions']
      const newCounts: Record<string, number> = {}
      for (const entity of entities) {
        try {
          const cfg = ENTITY_CONFIG[entity]
          const res = await api.request(`${cfg.apiEndpoint}?page=1&page_size=1`)
          if (res.data?.total !== undefined) newCounts[entity] = res.data.total
          else if (Array.isArray(res.data)) newCounts[entity] = res.data.length
          else newCounts[entity] = 0
        } catch { newCounts[entity] = 0 }
      }
      setCounts(newCounts as any)
    }
    loadCounts()
  }, [])

  /* -- Switch entity -- */
  const switchEntity = (entity: EntityKey) => {
    setCurrentEntity(entity)
    setSearch('')
    setPage(1)
  }

  /* -- Client-side search & pagination -- */
  const filteredData = data.filter(row => {
    if (!search) return true
    const lowerSearch = search.toLowerCase()
    return config.columns.some(col => {
      const val = row[col.data]
      return val && String(val).toLowerCase().includes(lowerSearch)
    })
  })

  const totalPages = Math.ceil(filteredData.length / pageSize)
  const paginatedData = filteredData.slice((page - 1) * pageSize, page * pageSize)


  /* -- Close menu on outside click -- */
  useEffect(() => {
    const handler = () => setOpenMenuId(null)
    document.addEventListener('click', handler)
    return () => document.removeEventListener('click', handler)
  }, [])

  /* -- Row Actions -- */
  const handleView = (row: any) => {
    setViewRecord(row)
    setViewOpen(true)
    setOpenMenuId(null)
  }

  const handleRequestUpdate = (row: any) => {
    setUpdateRecord(row)
    setUpdatePriority('Normal')
    setUpdateSelectedFields([])
    setUpdateFieldValues({})
    setUpdateReason('')
    setUpdateFile(null)
    setUpdateOpen(true)
    setOpenMenuId(null)
  }

  const handleRequestDelete = (row: any) => {
    setDeleteRecord(row)
    setDeleteReason('')
    setDeleteFile(null)
    setDeleteOpen(true)
    setOpenMenuId(null)
  }

  /* -- Toggle field for update modal -- */
  const toggleUpdateField = (key: string) => {
    setUpdateSelectedFields(prev => {
      if (prev.includes(key)) {
        const next = prev.filter(k => k !== key)
        setUpdateFieldValues(fv => { const copy = { ...fv }; delete copy[key]; return copy })
        return next
      }
      const currentVal = updateRecord?.[key]
      setUpdateFieldValues(fv => ({ ...fv, [key]: { current: String(currentVal ?? ''), expected: '' } }))
      return [...prev, key]
    })
  }

  /* -- Submit Update Request -- */
  const handleUpdateSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!updateRecord) return
    if (updateSelectedFields.length === 0) { toast.error('Please select at least one field to update'); return }
    for (const key of updateSelectedFields) {
      if (!updateFieldValues[key]?.expected?.trim()) {
        toast.error(`Please provide a new value for "${fieldLabel(key)}"`)
        return
      }
    }
    if (!updateReason.trim()) { toast.error('Please provide a description'); return }

    setUpdateSubmitting(true)
    try {
      const fd = new FormData()
      fd.append('entity_type', currentEntity)
      fd.append('record_id', String(updateRecord.id))
      fd.append('record_code', String(updateRecord[config.idField] || ''))
      fd.append('request_type', 'Update')
      fd.append('priority', updatePriority)
      fd.append('fields_to_update', JSON.stringify(updateSelectedFields))
      const currentValues: Record<string, string> = {}
      const expectedValues: Record<string, string> = {}
      updateSelectedFields.forEach(k => {
        currentValues[k] = updateFieldValues[k]?.current || ''
        expectedValues[k] = updateFieldValues[k]?.expected || ''
      })
      fd.append('current_value', JSON.stringify(currentValues))
      fd.append('expected_value', JSON.stringify(expectedValues))
      fd.append('reason', updateReason)
      if (updateFile) fd.append('file', updateFile)

      const res = await api.masterDataRequestUpdate(config.requestCategory, fd)
      toast.success(`Request ${res.data?.request_number || ''} submitted successfully!`)
      setUpdateOpen(false)
    } catch (err: any) {
      toast.error('Error: ' + err.message)
    } finally { setUpdateSubmitting(false) }
  }

  /* -- Submit Add Entry -- */
  const handleAddSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    for (const f of config.fields) {
      if (!addFieldValues[f]?.trim()) {
        toast.error(`Please fill in "${fieldLabel(f)}" — all fields are required`)
        return
      }
    }
    if (!addJustification.trim()) { toast.error('Please provide a justification'); return }

    setAddSubmitting(true)
    try {
      const fd = new FormData()
      fd.append('entity_type', currentEntity)
      fd.append('request_type', 'New')
      fd.append('priority', addPriority)
      fd.append('new_record_data', JSON.stringify(addFieldValues))
      fd.append('reason', addJustification)
      if (addFile) fd.append('file', addFile)

      const res = await api.masterDataRequestUpdate(config.requestCategory, fd)
      toast.success(`Add request ${res.data?.request_number || ''} submitted! Awaiting approval.`)
      setAddOpen(false)
    } catch (err: any) {
      toast.error('Error: ' + err.message)
    } finally { setAddSubmitting(false) }
  }

  /* -- Submit Delete -- */
  const handleDeleteSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!deleteRecord) return
    if (!deleteReason.trim()) { toast.error('Please provide a reason for deletion'); return }

    setDeleteSubmitting(true)
    try {
      const fd = new FormData()
      fd.append('entity_type', currentEntity)
      fd.append('record_id', String(deleteRecord.id))
      fd.append('record_code', String(deleteRecord[config.idField] || ''))
      fd.append('request_type', 'Delete')
      fd.append('priority', 'Normal')
      fd.append('reason', deleteReason)
      if (deleteFile) fd.append('file', deleteFile)

      const res = await api.masterDataRequestUpdate(config.requestCategory, fd)
      toast.success(`Deletion request ${res.data?.request_number || ''} submitted! Awaiting approval.`)
      setDeleteOpen(false)
    } catch (err: any) {
      toast.error('Error: ' + err.message)
    } finally { setDeleteSubmitting(false) }
  }

  /* -- Open Add Modal -- */
  const handleOpenAdd = () => {
    setAddPriority('Normal')
    setAddFieldValues({})
    setAddJustification('')
    setAddFile(null)
    setAddOpen(true)
  }

  /* -- Bulk Modal -- */
  const handleOpenBulk = () => {
    setBulkOperation('update')
    setBulkPriority('Normal')
    setBulkFile(null)
    setBulkReason('')
    setBulkPreview(null)
    setBulkValidation(null)
    setBulkOpen(true)
  }

  const handleBulkFileSelect = async (file: File) => {
    setBulkFile(file)
    setBulkValidation(null)

    // Parse preview
    const reader = new FileReader()
    reader.onload = (ev) => {
      try {
        const wb = XLSX.read(ev.target?.result, { type: 'binary' })
        const sheet = wb.Sheets[wb.SheetNames[0]]
        const json = XLSX.utils.sheet_to_json(sheet, { header: 1 }) as string[][]
        setBulkPreview(json.slice(0, 6))
      } catch { setBulkPreview(null) }
    }
    reader.readAsBinaryString(file)

    // Validate
    setBulkValidating(true)
    try {
      const fd = new FormData()
      fd.append('operation', bulkOperation)
      fd.append('file', file)
      const res = await api.masterDataValidateBulk(config.requestCategory, fd)
      const result = res.data
      setBulkValidation(result)
    } catch (err: any) {
      setBulkValidation({ valid: false, message: 'Validation failed: ' + err.message })
    } finally { setBulkValidating(false) }
  }

  const handleBulkSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!bulkFile) { toast.error('Please upload a file'); return }
    if (!bulkValidation?.valid) { toast.error('File must pass validation before submitting'); return }
    if (!bulkReason.trim()) { toast.error('Please provide a description'); return }

    setBulkSubmitting(true)
    try {
      const fd = new FormData()
      fd.append('entity_type', currentEntity)
      fd.append('request_type', 'Bulk ' + bulkOperation.charAt(0).toUpperCase() + bulkOperation.slice(1))
      fd.append('priority', bulkPriority)
      fd.append('operation', bulkOperation)
      fd.append('reason', bulkReason)
      fd.append('file', bulkFile)

      const res = await api.masterDataRequestUpdate(config.requestCategory, fd)
      toast.success(`Bulk request ${res.data?.request_number || ''} submitted! Awaiting admin approval.`)
      setBulkOpen(false)
    } catch (err: any) {
      toast.error('Error: ' + err.message)
    } finally { setBulkSubmitting(false) }
  }

  /* -- Export -- */
  const handleExport = () => {
    if (!data.length) { toast.warning('No data to export'); return }
    setExporting(true)
    try {
      const ws = XLSX.utils.json_to_sheet(data)
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, config.label)
      XLSX.writeFile(wb, `${config.label}_Export_${new Date().toISOString().slice(0, 10)}.xlsx`)
      toast.success(`Exported ${data.length} records`)
    } catch (err: any) {
      toast.error('Export failed: ' + err.message)
    } finally { setExporting(false) }
  }


  /* --------------------------------------------------------------
     RENDER
  -------------------------------------------------------------- */

  return (
    <div>
      {/* -- Entity Tiles -- */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 14, marginBottom: 24 }}>
        {(Object.entries(ENTITY_CONFIG) as [EntityKey, EntityConfig][]).map(([key, cfg]) => {
          const Icon = cfg.icon
          const isActive = key === currentEntity
          return (
            <div
              key={key}
              onClick={() => switchEntity(key)}
              style={{
                background: isActive ? '#f5f3ff' : '#fff',
                borderRadius: 10,
                padding: '18px 16px',
                border: `2px solid ${isActive ? '#8b5cf6' : '#e2e8f0'}`,
                cursor: 'pointer',
                transition: 'all 0.2s',
                textAlign: 'center',
                boxShadow: isActive ? '0 0 0 3px rgba(139, 92, 246, 0.12)' : 'none',
              }}
            >
              <div style={{ fontSize: '1.5rem', marginBottom: 8, color: cfg.iconColor }}>
                <Icon size={28} />
              </div>
              <div style={{ fontSize: '0.875rem', fontWeight: 600, color: '#334155' }}>{cfg.label}</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 700, color: '#7c3aed', marginTop: 4 }}>
                {counts[key]?.toLocaleString() || '-'}
              </div>
            </div>
          )
        })}
      </div>

      {/* -- Data Card -- */}
      <div style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '0.75rem', overflow: 'hidden' }}>
        {/* Card Header */}
        <div style={{ padding: '16px 24px', borderBottom: '1px solid #f1f5f9', background: '#f8fafc', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <h3 style={{ fontSize: '0.938rem', fontWeight: 600, color: '#0f172a', margin: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
            <Database size={16} color="#8b5cf6" />
            {config.label}
          </h3>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Input
              placeholder={`Search ${config.label.toLowerCase()}...`}
              value={search}
              onChange={e => { setSearch(e.target.value); setPage(1) }}
              style={{ width: 220 }}
            />
          </div>
        </div>

        {/* Toolbar */}
        <div style={{ padding: '14px 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid #f1f5f9' }}>
          <div style={{ display: 'flex', gap: 10 }}>
            <Button size="sm" onClick={handleOpenAdd} style={{ gap: 6 }}>
              <Plus size={14} /> Add New Entry
            </Button>
            <Button size="sm" variant="warning" onClick={handleOpenBulk} style={{ gap: 6 }}>
              <Upload size={14} /> Bulk Import / Mass Update
            </Button>
          </div>
          <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
              <span style={{ fontSize: '0.813rem', color: '#64748b' }}>Show</span>
              <select
                value={pageSize}
                onChange={e => { setPageSize(Number(e.target.value)); setPage(1) }}
                style={{ height: 32, padding: '0 10px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.813rem', color: '#334155', background: '#fff' }}
              >
                {[25, 50, 100, 200].map(s => <option key={s} value={s}>{s}</option>)}
              </select>
              <span style={{ fontSize: '0.813rem', color: '#64748b' }}>entries</span>
            </div>
            <Button size="sm" variant="success" onClick={handleExport} disabled={exporting} style={{ gap: 6 }}>
              {exporting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <FileSpreadsheet size={14} />}
              Export
            </Button>
          </div>
        </div>

        {/* Table */}
        {loading ? (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '48px 0', gap: 8 }}>
            <Loader2 size={22} style={{ animation: 'spin 1s linear infinite', color: '#7c3aed' }} />
            <span style={{ fontSize: '0.875rem', color: '#64748b' }}>Loading {config.label.toLowerCase()}...</span>
          </div>
        ) : (
          <>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead>
                  <tr>
                    {config.columns.map(col => (
                      <th key={col.data} style={{ background: '#f8fafc', color: '#475569', fontWeight: 600, fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.04em', padding: '12px 16px', borderBottom: '1px solid #e2e8f0', textAlign: 'left', whiteSpace: 'nowrap' }}>
                        {col.title}
                      </th>
                    ))}
                    <th style={{ background: '#f8fafc', color: '#475569', fontWeight: 600, fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.04em', padding: '12px 16px', borderBottom: '1px solid #e2e8f0', textAlign: 'left', width: 100 }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {paginatedData.length === 0 ? (
                    <tr>
                      <td colSpan={config.columns.length + 1} style={{ padding: 48, textAlign: 'center', color: '#94a3b8' }}>
                        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8 }}>
                          <Inbox size={32} color="#cbd5e1" />
                          <span style={{ fontSize: '0.875rem', fontWeight: 500 }}>No records found</span>
                        </div>
                      </td>
                    </tr>
                  ) : paginatedData.map((row: any) => (
                    <tr key={row.id} style={{ transition: 'background 0.1s' }} onMouseEnter={e => { e.currentTarget.style.background = '#f8fafc' }} onMouseLeave={e => { e.currentTarget.style.background = 'transparent' }}>
                      {config.columns.map(col => (
                        <td key={col.data} style={{ padding: '11px 16px', fontSize: '0.875rem', color: '#475569', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle' }}>
                          {(col.data === 'phase_status' || col.data === 'status') ? <StatusBadge status={row[col.data]} /> : (row[col.data] ?? '-')}
                        </td>
                      ))}
                      <td style={{ padding: '11px 16px', borderBottom: '1px solid #f1f5f9', verticalAlign: 'middle', position: 'relative' }}>
                        <div style={{ position: 'relative', display: 'inline-block' }}>
                          <button
                            onClick={e => { e.stopPropagation(); setOpenMenuId(openMenuId === row.id ? null : row.id) }}
                            style={{
                              display: 'inline-flex', alignItems: 'center', gap: 6,
                              padding: '5px 12px', fontSize: '0.75rem', fontWeight: 500,
                              background: '#fff', color: '#475569', border: '1px solid #e2e8f0',
                              borderRadius: 6, cursor: 'pointer', whiteSpace: 'nowrap', transition: 'all 0.15s',
                            }}
                          >
                            <MoreHorizontal size={13} /> Actions <ChevronDown size={10} style={{ color: '#94a3b8', transform: openMenuId === row.id ? 'rotate(180deg)' : 'none', transition: 'transform 0.2s' }} />
                          </button>
                          {openMenuId === row.id && (
                            <div style={{ position: 'absolute', right: 0, top: 'calc(100% + 4px)', zIndex: 9999, background: '#fff', border: '1px solid #e2e8f0', borderRadius: 8, boxShadow: '0 8px 24px rgba(0,0,0,0.12)', minWidth: 200, overflow: 'hidden' }}>
                              <button onClick={() => handleView(row)} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#475569', cursor: 'pointer', border: 'none', background: 'transparent', width: '100%', textAlign: 'left', transition: 'background 0.12s' }} onMouseEnter={e => e.currentTarget.style.background = '#f8fafc'} onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                                <Eye size={14} color="#3b82f6" /> View Details
                              </button>
                              <button onClick={() => handleRequestUpdate(row)} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#475569', cursor: 'pointer', border: 'none', background: 'transparent', width: '100%', textAlign: 'left', transition: 'background 0.12s' }} onMouseEnter={e => e.currentTarget.style.background = '#f8fafc'} onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                                <Pencil size={14} color="#f59e0b" /> Request Update
                              </button>
                              <div style={{ height: 1, background: '#f1f5f9', margin: '3px 0' }} />
                              <button onClick={() => handleRequestDelete(row)} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', fontSize: '0.813rem', fontWeight: 500, color: '#475569', cursor: 'pointer', border: 'none', background: 'transparent', width: '100%', textAlign: 'left', transition: 'background 0.12s' }} onMouseEnter={e => e.currentTarget.style.background = '#fef2f2'} onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                                <Trash2 size={14} color="#ef4444" /> Request Deletion
                              </button>
                            </div>
                          )}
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
                {filteredData.length > 0
                  ? `Showing ${(page - 1) * pageSize + 1} to ${Math.min(page * pageSize, filteredData.length)} of ${filteredData.length.toLocaleString()} records`
                  : 'No records found'}
                {filteredData.length < data.length && ` (filtered from ${data.length.toLocaleString()} total)`}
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


      {/* --------------------------------------------------------------
          VIEW DETAILS MODAL
      -------------------------------------------------------------- */}
      <Dialog open={viewOpen} onOpenChange={setViewOpen}>
        <DialogContent size="xl">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: '1.125rem' }}>
              <Eye size={18} color="#3b82f6" /> {config.label.slice(0, -1)} Details
            </DialogTitle>
          </DialogHeader>
          {viewRecord && (
            <div style={{ maxHeight: '68vh', overflowY: 'auto', padding: '8px 28px 28px' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px 32px' }}>
                {Object.entries(viewRecord).filter(([key]) => key !== 'id').map(([key, value]) => (
                  <div key={key} style={{ padding: '8px 0', borderBottom: '1px solid #f1f5f9' }}>
                    <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.04em', marginBottom: 3 }}>{fieldLabel(key)}</div>
                    <div style={{ fontSize: '0.875rem', color: '#1e293b', fontWeight: 500 }}>{String(value ?? '-')}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
          <DialogFooter>
            <Button variant="secondary" onClick={() => setViewOpen(false)}>Close</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* --------------------------------------------------------------
          REQUEST UPDATE MODAL
      -------------------------------------------------------------- */}
      <Dialog open={updateOpen} onOpenChange={setUpdateOpen}>
        <DialogContent size="xl">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: '1.125rem' }}>
              <Pencil size={18} color="#f59e0b" /> Request Update
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleUpdateSubmit}>
            <div style={{ maxHeight: '68vh', overflowY: 'auto', padding: '8px 28px 28px' }}>
              {/* Record & Priority */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 20 }}>
                <div>
                  <Label style={{ marginBottom: 8, display: 'block' }}>Record</Label>
                  <Input readOnly value={updateRecord ? `${updateRecord[config.idField] || ''} — ${updateRecord[config.fields[0]] || ''}` : ''} style={{ background: '#f8fafc', fontWeight: 600 }} />
                </div>
                <div>
                  <Label style={{ marginBottom: 8, display: 'block' }}>Priority</Label>
                  <Select value={updatePriority} onChange={e => setUpdatePriority(e.target.value)}>
                    {['Normal', 'High', 'Urgent', 'Low'].map(p => <option key={p} value={p}>{p}</option>)}
                  </Select>
                </div>
              </div>

              {/* Field Checkboxes */}
              <div style={{ marginBottom: 20 }}>
                <Label style={{ marginBottom: 8, display: 'block' }}>
                  Select Fields to Update <span style={{ fontSize: '0.75rem', color: '#94a3b8', fontWeight: 400 }}>(check one or more)</span>
                </Label>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, padding: 14, background: '#f8fafc', borderRadius: 10, border: '1px solid #e2e8f0' }}>
                  {config.fields.map(f => (
                    <label key={f} style={{ display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer', background: '#fff', padding: '7px 12px', borderRadius: 6, border: `1px solid ${updateSelectedFields.includes(f) ? '#8b5cf6' : '#e2e8f0'}`, fontSize: '0.813rem', transition: 'all 0.15s', color: updateSelectedFields.includes(f) ? '#6d28d9' : '#475569', fontWeight: updateSelectedFields.includes(f) ? 600 : 400 }}>
                      <input type="checkbox" checked={updateSelectedFields.includes(f)} onChange={() => toggleUpdateField(f)} style={{ accentColor: '#7c3aed', width: 15, height: 15 }} />
                      {fieldLabel(f)}
                    </label>
                  ))}
                </div>
              </div>

              {/* Per-field update cards */}
              {updateSelectedFields.length === 0 ? (
                <p style={{ textAlign: 'center', fontSize: '0.813rem', color: '#94a3b8', padding: '20px 0' }}>Select one or more fields above to update</p>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginBottom: 20 }}>
                  {updateSelectedFields.map(key => {
                    const hasOptions = FIELD_DROPDOWN_OPTIONS[key]
                    return (
                      <div key={key} style={{ borderRadius: 10, border: '1px solid #e2e8f0', background: '#f8fafc', padding: 16 }}>
                        <div style={{ fontSize: '0.813rem', fontWeight: 600, color: '#475569', marginBottom: 10, display: 'flex', alignItems: 'center', gap: 6, textTransform: 'uppercase', letterSpacing: '0.03em' }}>
                          <Pencil size={12} color="#8b5cf6" /> {fieldLabel(key)}
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 28px 1fr', gap: 10, alignItems: 'center' }}>
                          <div>
                            <span style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', display: 'block', marginBottom: 5 }}>Current Value</span>
                            <input type="text" readOnly value={updateFieldValues[key]?.current || ''} style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.875rem', background: '#fff', color: '#64748b' }} />
                          </div>
                          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#8b5cf6' }}>
                            <ArrowRight size={16} />
                          </div>
                          <div>
                            <span style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', display: 'block', marginBottom: 5 }}>New Value</span>
                            {hasOptions ? (
                              <select value={updateFieldValues[key]?.expected || ''} onChange={e => setUpdateFieldValues(fv => ({ ...fv, [key]: { ...fv[key], expected: e.target.value } }))} style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.875rem', background: '#fff', color: '#0f172a' }}>
                                <option value="">-- Select --</option>
                                {hasOptions.map(o => <option key={o} value={o}>{o}</option>)}
                              </select>
                            ) : (
                              <input type="text" placeholder="Enter new value..." value={updateFieldValues[key]?.expected || ''} onChange={e => setUpdateFieldValues(fv => ({ ...fv, [key]: { ...fv[key], expected: e.target.value } }))} style={{ width: '100%', height: 36, padding: '0 12px', border: '1px solid #e2e8f0', borderRadius: 6, fontSize: '0.875rem', background: '#fff', color: '#0f172a' }} />
                            )}
                          </div>
                        </div>
                      </div>
                    )
                  })}
                </div>
              )}

              {/* Reason */}
              <div style={{ marginBottom: 20 }}>
                <Label style={{ marginBottom: 8, display: 'block' }}>Detailed Description / Reason *</Label>
                <Textarea rows={3} placeholder="Provide a clear justification for this change..." value={updateReason} onChange={e => setUpdateReason(e.target.value)} required />
              </div>

              {/* File */}
              <div>
                <Label style={{ marginBottom: 8, display: 'block' }}>Supporting Document (Optional)</Label>
                <input type="file" accept=".csv,.xlsx,.xls,.pdf,.png,.jpg,.docx" onChange={e => setUpdateFile(e.target.files?.[0] || null)} style={{ fontSize: '0.875rem' }} />
                <p style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: 4 }}>Accepted: CSV, Excel, PDF, Images, Word (max 10MB)</p>
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="secondary" onClick={() => setUpdateOpen(false)}>Cancel</Button>
              <Button type="submit" disabled={updateSubmitting}>
                {updateSubmitting && <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} />}
                Submit Request
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>


      {/* --------------------------------------------------------------
          ADD NEW ENTRY MODAL
      -------------------------------------------------------------- */}
      <Dialog open={addOpen} onOpenChange={setAddOpen}>
        <DialogContent size="xl">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: '1.125rem' }}>
              <Plus size={18} color="#10b981" /> Add New {config.label.slice(0, -1)} Entry
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleAddSubmit}>
            <div style={{ maxHeight: '68vh', overflowY: 'auto', padding: '8px 28px 28px' }}>
              {/* Priority */}
              <div style={{ marginBottom: 20 }}>
                <Label style={{ marginBottom: 8, display: 'block' }}>Priority</Label>
                <Select value={addPriority} onChange={e => setAddPriority(e.target.value)}>
                  {['Normal', 'High', 'Urgent', 'Low'].map(p => <option key={p} value={p}>{p}</option>)}
                </Select>
              </div>

              {/* Dynamic fields */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 24 }}>
                {config.fields.map(f => {
                  const hasOptions = FIELD_DROPDOWN_OPTIONS[f]
                  return (
                    <div key={f}>
                      <Label style={{ marginBottom: 8, display: 'block' }}>{fieldLabel(f)} *</Label>
                      {hasOptions ? (
                        <Select value={addFieldValues[f] || ''} onChange={e => setAddFieldValues(prev => ({ ...prev, [f]: e.target.value }))} required>
                          <option value="">-- Select --</option>
                          {hasOptions.map(o => <option key={o} value={o}>{o}</option>)}
                        </Select>
                      ) : (
                        <Input placeholder={`Enter ${fieldLabel(f).toLowerCase()}`} value={addFieldValues[f] || ''} onChange={e => setAddFieldValues(prev => ({ ...prev, [f]: e.target.value }))} required />
                      )}
                    </div>
                  )
                })}
              </div>

              {/* Justification */}
              <div style={{ marginBottom: 20 }}>
                <Label style={{ marginBottom: 8, display: 'block' }}>Justification / Reason *</Label>
                <Textarea rows={3} placeholder="Explain why this entry should be added..." value={addJustification} onChange={e => setAddJustification(e.target.value)} required />
              </div>

              {/* File */}
              <div>
                <Label style={{ marginBottom: 8, display: 'block' }}>Supporting Document (Optional)</Label>
                <input type="file" accept=".csv,.xlsx,.xls,.pdf,.png,.jpg,.docx" onChange={e => setAddFile(e.target.files?.[0] || null)} style={{ fontSize: '0.875rem' }} />
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="secondary" onClick={() => setAddOpen(false)}>Cancel</Button>
              <Button type="submit" disabled={addSubmitting} variant="default" style={{ background: '#10b981', gap: 6 }}>
                {addSubmitting && <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} />}
                <Plus size={14} /> Submit Add Request
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* --------------------------------------------------------------
          DELETE REQUEST MODAL
      -------------------------------------------------------------- */}
      <Dialog open={deleteOpen} onOpenChange={setDeleteOpen}>
        <DialogContent size="md">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: '1.125rem', color: '#dc2626' }}>
              <Trash2 size={18} color="#dc2626" /> Request Record Deletion
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleDeleteSubmit}>
            <div style={{ padding: '8px 28px 28px' }}>
              {/* Warning banner */}
              <div style={{ background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 10, padding: '14px 16px', marginBottom: 20, display: 'flex', alignItems: 'flex-start', gap: 10 }}>
                <AlertTriangle size={18} color="#dc2626" style={{ flexShrink: 0, marginTop: 2 }} />
                <div style={{ fontSize: '0.813rem', color: '#991b1b' }}>
                  <strong>Warning:</strong> This action requests permanent deletion of a record. All associated data will be removed after admin approval.
                </div>
              </div>

              {/* Record info */}
              {deleteRecord && (
                <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 8, padding: 12, marginBottom: 18 }}>
                  <div style={{ fontSize: '0.813rem', fontWeight: 600, color: '#475569' }}>Record: <span style={{ color: '#0f172a' }}>{deleteRecord[config.idField]}</span></div>
                </div>
              )}

              <div style={{ marginBottom: 20 }}>
                <Label style={{ marginBottom: 8, display: 'block' }}>Reason for Deletion *</Label>
                <Textarea rows={3} placeholder="Clearly explain why this record should be deleted..." value={deleteReason} onChange={e => setDeleteReason(e.target.value)} required />
              </div>

              <div>
                <Label style={{ marginBottom: 8, display: 'block' }}>Supporting Document (Optional)</Label>
                <input type="file" accept=".csv,.xlsx,.xls,.pdf,.png,.jpg,.docx" onChange={e => setDeleteFile(e.target.files?.[0] || null)} style={{ fontSize: '0.875rem' }} />
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="secondary" onClick={() => setDeleteOpen(false)}>Cancel</Button>
              <Button type="submit" variant="destructive" disabled={deleteSubmitting} style={{ gap: 6 }}>
                {deleteSubmitting && <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} />}
                <Trash2 size={14} /> Confirm Deletion Request
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* ──────────────────────────────────────────────────────────────
          BULK IMPORT MODAL
      ────────────────────────────────────────────────────────────── */}
      <Dialog open={bulkOpen} onOpenChange={setBulkOpen}>
        <DialogContent size="xl">
          <DialogHeader>
            <DialogTitle style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: '1.125rem' }}>
              <Upload size={18} color="#f59e0b" /> Bulk Import / Mass Update
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleBulkSubmit}>
            <div style={{ maxHeight: '68vh', overflowY: 'auto', padding: '8px 28px 28px' }}>

              {/* Info banner */}
              <div style={{ background: '#eff6ff', border: '1px solid #bfdbfe', borderRadius: 8, padding: '12px 16px', marginBottom: 18, display: 'flex', alignItems: 'flex-start', gap: 10 }}>
                <Info size={16} color="#1e40af" style={{ flexShrink: 0, marginTop: 2 }} />
                <p style={{ fontSize: '0.813rem', color: '#1e40af', fontWeight: 500, margin: 0, lineHeight: 1.5 }}>
                  Upload a CSV/Excel file to request bulk changes. All changes require admin approval before they are applied to the database.
                </p>
              </div>

              {/* Operation & Priority row */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 18 }}>
                <div>
                  <Label style={{ marginBottom: 8, display: 'block' }}>Operation Type *</Label>
                  <Select value={bulkOperation} onChange={e => { setBulkOperation(e.target.value); setBulkValidation(null); if (bulkFile) { handleBulkFileSelect(bulkFile) } }}>
                    <option value="update">Mass Update (modify existing records)</option>
                    <option value="add">Bulk Add (insert new records)</option>
                    <option value="delete">Bulk Delete (remove records)</option>
                  </Select>
                </div>
                <div>
                  <Label style={{ marginBottom: 8, display: 'block' }}>Priority</Label>
                  <Select value={bulkPriority} onChange={e => setBulkPriority(e.target.value)}>
                    {['Normal', 'High', 'Urgent', 'Low'].map(p => <option key={p} value={p}>{p}</option>)}
                  </Select>
                </div>
              </div>

              {/* Operation-specific hint */}
              <div style={{
                background: bulkOperation === 'update' ? '#fefce8' : bulkOperation === 'add' ? '#ecfdf5' : '#fef2f2',
                border: `1px solid ${bulkOperation === 'update' ? '#fde68a' : bulkOperation === 'add' ? '#a7f3d0' : '#fecaca'}`,
                borderRadius: 8, padding: '12px 16px', marginBottom: 18, fontSize: '0.813rem', lineHeight: 1.6,
                color: bulkOperation === 'update' ? '#92400e' : bulkOperation === 'add' ? '#065f46' : '#991b1b',
              }}>
                {bulkOperation === 'update' && (
                  <><strong>Mass Update:</strong> File must include the ID column (<code style={{ background: '#fff', padding: '1px 5px', borderRadius: 3, fontSize: '0.75rem', border: '1px solid #e2e8f0' }}>{config.idField}</code>) with existing record IDs that are already present in the database, along with the column(s) in which changes need to be made. Only records matching existing IDs will be processed.</>
                )}
                {bulkOperation === 'add' && (
                  <><strong>Bulk Add:</strong> File must include ALL required columns: <code style={{ background: '#fff', padding: '1px 5px', borderRadius: 3, fontSize: '0.75rem', border: '1px solid #e2e8f0' }}>{config.fields.join(', ')}</code>. Every field must have a value. Choice fields must use allowed values only. Duplicate records are not permitted.</>
                )}
                {bulkOperation === 'delete' && (
                  <><strong>Bulk Delete:</strong> File must include only the ID column (<code style={{ background: '#fff', padding: '1px 5px', borderRadius: 3, fontSize: '0.75rem', border: '1px solid #e2e8f0' }}>{config.idField}</code>) containing IDs of records to remove. All IDs must already exist in the database — non-existent IDs will be rejected.</>
                )}
              </div>

              {/* File upload zone */}
              <div style={{ marginBottom: 18 }}>
                <Label style={{ marginBottom: 8, display: 'block' }}>Upload File (CSV/Excel) *</Label>
                {!bulkFile ? (
                  <div
                    onDragOver={e => { e.preventDefault(); e.currentTarget.style.borderColor = '#8b5cf6'; e.currentTarget.style.background = '#f5f3ff' }}
                    onDragLeave={e => { e.currentTarget.style.borderColor = '#e2e8f0'; e.currentTarget.style.background = '#f8fafc' }}
                    onDrop={e => { e.preventDefault(); e.currentTarget.style.borderColor = '#e2e8f0'; e.currentTarget.style.background = '#f8fafc'; const f = e.dataTransfer.files[0]; if (f) handleBulkFileSelect(f) }}
                    onClick={() => bulkFileInputRef.current?.click()}
                    style={{ border: '2px dashed #e2e8f0', borderRadius: 10, padding: '28px 20px', textAlign: 'center', cursor: 'pointer', background: '#f8fafc', transition: 'all 0.2s' }}>
                    <Upload size={28} color="#94a3b8" style={{ margin: '0 auto 10px' }} />
                    <p style={{ fontSize: '0.875rem', color: '#475569', fontWeight: 500, margin: '0 0 4px' }}>
                      <strong>Click to upload</strong> or drag & drop
                    </p>
                    <p style={{ fontSize: '0.75rem', color: '#94a3b8', margin: 0 }}>CSV, XLSX format &bull; Max 10MB</p>
                  </div>
                ) : (
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '10px 14px', background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 8 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <FileSpreadsheet size={18} color="#10b981" />
                      <span style={{ fontSize: '0.813rem', fontWeight: 600, color: '#334155' }}>
                        {bulkFile.name} <span style={{ fontWeight: 400, color: '#64748b' }}>({(bulkFile.size / 1024).toFixed(1)} KB)</span>
                      </span>
                    </div>
                    <button type="button" onClick={() => { setBulkFile(null); setBulkPreview(null); setBulkValidation(null); if (bulkFileInputRef.current) bulkFileInputRef.current.value = '' }}
                      style={{ display: 'flex', alignItems: 'center', gap: 4, background: 'none', border: 'none', color: '#ef4444', cursor: 'pointer', fontSize: '0.75rem', fontWeight: 500, padding: '4px 8px', borderRadius: 4 }}>
                      <X size={12} /> Remove
                    </button>
                  </div>
                )}
                <input ref={bulkFileInputRef} type="file" accept=".csv,.xlsx,.xls" onChange={e => { const f = e.target.files?.[0]; if (f) handleBulkFileSelect(f) }} style={{ display: 'none' }} />
              </div>

              {/* Validation results */}
              {bulkValidating && (
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '14px 16px', background: '#f0f9ff', borderRadius: 8, border: '1px solid #bae6fd', marginBottom: 16, fontSize: '0.813rem', color: '#0369a1' }}>
                  <Loader2 size={15} style={{ animation: 'spin 1s linear infinite' }} /> Validating file against database...
                </div>
              )}
              {bulkValidation && !bulkValidating && (
                <div style={{ marginBottom: 16 }}>
                  {bulkValidation.valid ? (
                    <div style={{ background: '#ecfdf5', border: '1px solid #a7f3d0', borderRadius: 8, padding: '14px 16px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: '0.875rem', fontWeight: 600, color: '#065f46', marginBottom: 6 }}>
                        <CheckCircle size={16} /> {bulkValidation.message || 'Validation Passed'}
                      </div>
                      <div style={{ fontSize: '0.75rem', color: '#047857', display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                        <span><strong>{bulkValidation.row_count}</strong> row(s) ready to process</span>
                        <span style={{ color: '#a7f3d0' }}>|</span>
                        <span>Operation: <strong>{bulkOperation}</strong></span>
                        {bulkValidation.columns_found && bulkValidation.columns_found.length > 0 && (
                          <><span style={{ color: '#a7f3d0' }}>|</span><span>Columns: {bulkValidation.columns_found.join(', ')}</span></>
                        )}
                      </div>
                      {bulkValidation.warnings && bulkValidation.warnings.length > 0 && (
                        <div style={{ marginTop: 10, padding: '8px 12px', background: '#fffbeb', borderRadius: 6, fontSize: '0.75rem', color: '#92400e' }}>
                          <strong style={{ display: 'flex', alignItems: 'center', gap: 4, marginBottom: 4 }}><AlertTriangle size={11} /> Warnings:</strong>
                          <ul style={{ margin: '4px 0 0', paddingLeft: 16, listStyle: 'disc' }}>
                            {bulkValidation.warnings.map((w, i) => <li key={i} style={{ marginBottom: 2 }}>{w}</li>)}
                          </ul>
                        </div>
                      )}
                    </div>
                  ) : (
                    <div style={{ background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 8, padding: '14px 16px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: '0.875rem', fontWeight: 600, color: '#991b1b', marginBottom: 6 }}>
                        <XCircle size={16} /> {bulkValidation.message || 'Validation Failed'}
                      </div>
                      {bulkValidation.errors && bulkValidation.errors.length > 0 && (
                        <ul style={{ fontSize: '0.75rem', color: '#b91c1c', margin: '8px 0', paddingLeft: 18, listStyle: 'disc' }}>
                          {bulkValidation.errors.slice(0, 8).map((err, i) => <li key={i} style={{ marginBottom: 3 }}>{err}</li>)}
                          {bulkValidation.errors.length > 8 && <li style={{ color: '#6b7280' }}>...and {bulkValidation.errors.length - 8} more errors</li>}
                        </ul>
                      )}
                      {bulkValidation.warnings && bulkValidation.warnings.length > 0 && (
                        <div style={{ marginTop: 8, padding: '8px 12px', background: '#fffbeb', borderRadius: 6, fontSize: '0.75rem', color: '#92400e' }}>
                          <strong style={{ display: 'flex', alignItems: 'center', gap: 4, marginBottom: 4 }}><AlertTriangle size={11} /> Warnings:</strong>
                          <ul style={{ margin: '4px 0 0', paddingLeft: 16, listStyle: 'disc' }}>
                            {bulkValidation.warnings.map((w, i) => <li key={i} style={{ marginBottom: 2 }}>{w}</li>)}
                          </ul>
                        </div>
                      )}
                      <div style={{ marginTop: 10, fontSize: '0.75rem', color: '#4f46e5', display: 'flex', alignItems: 'center', gap: 6 }}>
                        <Info size={12} /> Fix the errors in your file and re-upload to proceed.
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Preview table */}
              {bulkPreview && bulkPreview.length > 1 && (
                <div style={{ marginBottom: 18 }}>
                  <div style={{ fontSize: '0.688rem', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.04em', marginBottom: 8 }}>Preview (first 5 rows)</div>
                  <div style={{ overflowX: 'auto', borderRadius: 8, border: '1px solid #e2e8f0', maxHeight: 220 }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.75rem' }}>
                      <thead>
                        <tr>
                          {bulkPreview[0]?.map((h: any, i: number) => (
                            <th key={i} style={{ background: '#f8fafc', padding: '8px 10px', fontWeight: 600, borderBottom: '1px solid #e2e8f0', textAlign: 'left', whiteSpace: 'nowrap', color: '#475569', position: 'sticky', top: 0 }}>{h}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {bulkPreview.slice(1, 6).map((row: any[], ri: number) => (
                          <tr key={ri}>
                            {row.map((cell: any, ci: number) => (
                              <td key={ci} style={{ padding: '7px 10px', borderBottom: '1px solid #f1f5f9', color: '#475569', whiteSpace: 'nowrap' }}>{cell ?? ''}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  {bulkPreview.length > 6 && (
                    <p style={{ fontSize: '0.688rem', color: '#94a3b8', marginTop: 6 }}>...and {bulkPreview.length - 6} more rows in file</p>
                  )}
                </div>
              )}

              {/* Reason / Description */}
              <div>
                <Label style={{ marginBottom: 8, display: 'block' }}>Description / Justification *</Label>
                <Textarea rows={3} placeholder="Explain the purpose of this bulk change..." value={bulkReason} onChange={e => setBulkReason(e.target.value)} required />
              </div>
            </div>
            <DialogFooter>
              <Button type="button" variant="secondary" onClick={() => setBulkOpen(false)}>Cancel</Button>
              <Button type="submit" disabled={bulkSubmitting || !bulkValidation?.valid} variant="default" style={{ gap: 6 }}>
                {bulkSubmitting ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : <Upload size={14} />}
                Submit Bulk Request
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
