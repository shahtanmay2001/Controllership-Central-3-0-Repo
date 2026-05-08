import { useEffect, useState, useCallback } from 'react'
import { api } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '@/components/ui/dialog'
import { Loader2, ChevronLeft, ChevronRight, Eye } from 'lucide-react'
import { toast } from 'sonner'

function StatusBadge({ status }: { status: string }) {
  const map: Record<string, 'default' | 'success' | 'warning' | 'destructive' | 'secondary'> = {
    Open: 'destructive', 'In Progress': 'warning', Resolved: 'success', Closed: 'secondary',
  }
  return <Badge variant={map[status] ?? 'secondary'}>{status || '-'}</Badge>
}

function SeverityBadge({ severity }: { severity: string }) {
  const map: Record<string, 'default' | 'success' | 'warning' | 'destructive' | 'secondary'> = {
    Critical: 'destructive', High: 'warning', Medium: 'default', Low: 'secondary',
  }
  return <Badge variant={map[severity] ?? 'secondary'}>{severity || '-'}</Badge>
}

export default function IssuesPage() {
  const [items, setItems] = useState<any[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pageSize] = useState(50)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [loading, setLoading] = useState(false)
  const [viewItem, setViewItem] = useState<any>(null)
  const [viewOpen, setViewOpen] = useState(false)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, unknown> = {
        page, limit: pageSize,
        ...(search && { search }),
        ...(statusFilter && { status: statusFilter }),
      }
      const res = await api.getIssues(params)
      setItems(res.data?.items || res.items || [])
      setTotal(res.data?.total || res.total || 0)
    } catch (err: any) {
      toast.error('Failed to load issues: ' + err.message)
    } finally {
      setLoading(false)
    }
  }, [page, pageSize, search, statusFilter])

  useEffect(() => { load() }, [load])

  const totalPages = Math.ceil(total / pageSize)

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-xl font-semibold text-slate-900">Issue Log</h1>
        <p className="text-sm text-slate-500 mt-0.5">Work transition issues and escalations</p>
      </div>

      <Card className="mb-4">
        <CardContent className="p-4">
          <div className="flex gap-4 items-end">
            <div className="flex-1 space-y-1">
              <Label>Search</Label>
              <Input placeholder="Search issues..." value={search} onChange={(e) => setSearch(e.target.value)} />
            </div>
            <div className="w-48 space-y-1">
              <Label>Status</Label>
              <Select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
                <option value="">All Statuses</option>
                {['Open', 'In Progress', 'Resolved', 'Closed'].map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </Select>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm">Issues</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          {loading ? (
            <div className="flex justify-center items-center py-12"><Loader2 className="h-6 w-6 animate-spin text-violet-600" /></div>
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b bg-slate-50">
                      {['ID', 'Title', 'Reported By', 'Assigned To', 'Severity', 'Status', 'Date', 'Actions'].map((h) => (
                        <th key={h} className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wide">{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {items.length === 0 ? (
                      <tr><td colSpan={8} className="px-4 py-12 text-center text-slate-400">No issues found</td></tr>
                    ) : items.map((item: any) => (
                      <tr key={item.id} className="border-b last:border-0 hover:bg-slate-50">
                        <td className="px-4 py-2.5 text-xs text-slate-500">{item.id}</td>
                        <td className="px-4 py-2.5 max-w-[200px] truncate text-slate-700">{item.title || item.issue_description || '-'}</td>
                        <td className="px-4 py-2.5 text-slate-600">{item.reported_by || item.reporter || '-'}</td>
                        <td className="px-4 py-2.5 text-slate-600">{item.assigned_to || '-'}</td>
                        <td className="px-4 py-2.5"><SeverityBadge severity={item.severity} /></td>
                        <td className="px-4 py-2.5"><StatusBadge status={item.status} /></td>
                        <td className="px-4 py-2.5 text-xs text-slate-400">
                          {item.reported_date || item.created_date
                            ? new Date(item.reported_date || item.created_date).toLocaleDateString()
                            : '-'}
                        </td>
                        <td className="px-4 py-2.5">
                          <Button size="icon" variant="ghost" className="h-7 w-7"
                            onClick={() => { setViewItem(item); setViewOpen(true) }}>
                            <Eye className="h-3.5 w-3.5" />
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="flex items-center justify-between px-4 py-3 border-t">
                <span className="text-xs text-slate-500">
                  {total > 0 ? `Showing ${(page - 1) * pageSize + 1}–${Math.min(page * pageSize, total)} of ${total.toLocaleString()}` : 'No results'}
                </span>
                <div className="flex items-center gap-1">
                  <Button size="icon" variant="ghost" className="h-7 w-7" disabled={page <= 1} onClick={() => setPage(p => p - 1)}>
                    <ChevronLeft className="h-4 w-4" />
                  </Button>
                  <span className="text-xs px-2">Page {page} of {totalPages || 1}</span>
                  <Button size="icon" variant="ghost" className="h-7 w-7" disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}>
                    <ChevronRight className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>

      {/* View Modal */}
      <Dialog open={viewOpen} onOpenChange={setViewOpen}>
        <DialogContent size="md">
          <DialogHeader>
            <DialogTitle>Issue Details</DialogTitle>
          </DialogHeader>
          {viewItem && (
            <div className="p-6 max-h-[60vh] overflow-y-auto space-y-3">
              {Object.entries({
                'ID': viewItem.id,
                'Title': viewItem.title || viewItem.issue_description,
                'Status': viewItem.status,
                'Severity': viewItem.severity,
                'Reported By': viewItem.reported_by || viewItem.reporter,
                'Assigned To': viewItem.assigned_to,
                'Description': viewItem.description || viewItem.issue_description,
                'Resolution': viewItem.resolution,
                'Date Reported': viewItem.reported_date ? new Date(viewItem.reported_date).toLocaleString() : '-',
              }).map(([label, value]) => (
                <div key={label} className="flex">
                  <span className="w-36 shrink-0 text-xs font-medium text-slate-500 uppercase">{label}</span>
                  <span className="text-sm text-slate-800">{String(value ?? '-')}</span>
                </div>
              ))}
            </div>
          )}
          <DialogFooter>
            <Button variant="secondary" onClick={() => setViewOpen(false)}>Close</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}


